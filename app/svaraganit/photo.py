"""Photograph of a printed page -> question text a blind learner can trust.

The learner cannot look at the page to spot a misread digit, so one AI reading is never enough. The page is read twice, from
two differently prepared images. Where the readings differ, the learner is told and chooses. A third reading shows which version has more support, but the learner still decides.
Two readings can still share a mistake; `scripts/photobench.py` measures how often that happens.
"""

from __future__ import annotations

import io
import re
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image, ImageOps
from pydantic import BaseModel, Field

from .diagrams.preprocessing import ImageError, image_from_bytes
from .genai_gateway import GenAIError, GenAIGateway

MAX_QUESTIONS, MAX_TEXT, MAX_DOUBTS, READ_SIZE = 10, 1500, 6, 1600
_SIGNS = {"×": "*", "·": "*", "⋅": "*", "÷": "/", "−": "-", "–": "-", "—": "-", "²": "^2", "³": "^3"}
UNREAD = "[?]"
_TOKEN = re.compile(r"\[\?\]|\d+(?:\.\d+)?|[^\W\d_²³]+(?:[\u0900-\u097f\u0b80-\u0bff\u200c\u200d]+)*|[-+*/=^()<>%×·⋅÷−–—²³√°_]", re.UNICODE)


class Segment(BaseModel):
    """Agreed text, or a place where the two readings differ. An empty reading means that nothing was seen there."""

    text: str = ""
    options: List[str] = Field(default_factory=list)
    votes: List[int] = Field(default_factory=list, description="how many of the readings support each option, when a third reading settled it")


class PhotoQuestion(BaseModel):
    number: str = ""
    locale: str
    segments: List[Segment]
    doubts: int
    needs_figure: bool = False
    status: str  # agreed | doubts | unclear


class PhotoResult(BaseModel):
    questions: List[PhotoQuestion]
    issues: List[str] = Field(default_factory=list)


@dataclass
class _Tok:
    key: str
    start: int
    end: int


def _tokens(text: str) -> List[_Tok]:
    out: List[_Tok] = []
    for m in _TOKEN.finditer(text):
        s = m.group()
        if s in "-–—" and m.start() and m.end() < len(text) and text[m.start() - 1].isalpha() and text[m.end()].isalpha() and len(re.findall(r"[^\W\d_]+", text[max(0, m.start() - 3) : m.end() + 3])[0]) > 1:
            continue  # a hyphen inside a word, not a minus sign
        key = "".join(_SIGNS[c] if c in _SIGNS else str(unicodedata.digit(c)) if c.isdigit() else c for c in unicodedata.normalize("NFC", s))
        if s in "²³":  # x² and x^2 are the same print
            out += [_Tok("^", m.start(), m.start()), _Tok(key[1], m.start(), m.end())]
            continue
        out.append(_Tok(key if len(key) == 1 else key.casefold(), m.start(), m.end()))  # x and X stay different symbols
    return out


def compare(a: str, b: str) -> List[Segment]:
    """Split reading `a` into agreed text and disagreements with reading `b`. Only spacing and punctuation are ignored."""
    ta, tb = _tokens(a), _tokens(b)
    segs: List[Segment] = []
    done = 0

    def agreed(upto: int) -> None:
        nonlocal done
        if upto > done:
            segs.append(Segment(text=a[done:upto]))
            done = upto

    for op, i1, i2, j1, j2 in SequenceMatcher(None, [t.key for t in ta], [t.key for t in tb], autojunk=False).get_opcodes():
        if op == "equal":
            continue
        at = ta[i1].start if i1 < len(ta) else len(a)
        end = ta[i2 - 1].end if i2 > i1 else at
        agreed(at)
        segs.append(Segment(options=[a[at:end].strip(), b[tb[j1].start : tb[j2 - 1].end].strip() if j2 > j1 else ""]))
        done = end
    agreed(len(a))
    return segs


def _language(text: str, fallback: str) -> str:
    n = {"hi": len(re.findall("[\u0900-\u097f]", text)), "ta": len(re.findall("[\u0b80-\u0bff]", text)), "en": len(re.findall("[A-Za-z]{2,}", text)) * 2}
    best = max(n, key=lambda k: n[k])
    return best if n[best] else fallback


def _clean(raw: Any) -> List[Dict[str, Any]]:
    items = raw.get("questions") if isinstance(raw, dict) else None
    if not isinstance(items, list):
        raise GenAIError("INVALID_PROPOSAL")
    out = []
    for q in items[:MAX_QUESTIONS]:
        text = q.get("text") if isinstance(q, dict) else None
        if isinstance(text, str) and text.strip():
            text = "".join(c for c in text if c in "\n\u200c\u200d" or unicodedata.category(c)[0] != "C")
            out.append({"number": str(q.get("number") or "")[:12], "text": re.sub(r"[ \t]+", " ", text).strip()[:MAX_TEXT], "figure": q.get("needs_figure") is True})
    return out


def prepare(data: bytes) -> Tuple[bytes, bytes]:
    """Two PNG versions of the photo: as taken, and evened-out greyscale. Location and camera details are dropped."""
    image_from_bytes(data)  # size, format and decompression limits
    try:
        with Image.open(io.BytesIO(data), formats=("PNG", "JPEG")) as im:
            im = ImageOps.exif_transpose(im)
            rgb = Image.new("RGB", im.size, "white")
            rgb.paste(im.convert("RGB"), mask=im.convert("RGBA").getchannel("A") if im.mode in ("RGBA", "LA", "P") else None)
    except (OSError, ValueError) as exc:
        raise ImageError("This file is not a readable PNG or JPEG image.", "BAD_IMAGE") from exc
    rgb.thumbnail((READ_SIZE, READ_SIZE), Image.Resampling.LANCZOS)
    grey = ImageOps.autocontrast(rgb.convert("L"), cutoff=2)
    out = []
    for im in (rgb, grey.resize((round(grey.width * 0.85), round(grey.height * 0.85)), Image.Resampling.BICUBIC)):
        buf = io.BytesIO()
        im.save(buf, "PNG")
        out.append(buf.getvalue())
    return out[0], out[1]


def combine(first: Any, second: Any, fallback: str) -> PhotoResult:
    """Pair up the questions of two readings and mark every difference."""
    a, b = _clean(first), _clean(second)
    left = list(b)
    out: List[PhotoQuestion] = []

    def closeness(x: Dict[str, Any], y: Dict[str, Any]) -> float:
        return SequenceMatcher(None, [t.key for t in _tokens(x["text"])], [t.key for t in _tokens(y["text"])], autojunk=False).ratio()

    for q in a:
        mate: Optional[Dict[str, Any]] = max(left, key=lambda y: closeness(q, y), default=None)
        if mate is not None and closeness(q, mate) >= 0.5:
            left.remove(mate)
            segs = compare(q["text"], mate["text"])
            doubts = sum(bool(s.options) for s in segs)
            status = "unclear" if doubts > MAX_DOUBTS or UNREAD in q["text"] + mate["text"] else "doubts" if doubts else "agreed"
            figure = q["figure"] or mate["figure"]
        else:
            segs, doubts, status, figure = [Segment(text=q["text"])], 0, "unclear", q["figure"]
        out.append(PhotoQuestion(number=q["number"], locale=_language(q["text"], fallback), segments=segs, doubts=doubts, needs_figure=figure, status=status))
    issues = ["ONE_READING_ONLY"] if left else []  # the second reading saw a question the first did not
    return PhotoResult(questions=out, issues=issues + ([] if out else ["NO_QUESTION_FOUND"]))


def add_votes(result: PhotoResult, third: Any) -> PhotoResult:
    """Count which option a third reading supports. This informs the learner's choice and never makes it."""
    seen = [q["text"] for q in _clean(third)]
    for q in result.questions:
        if q.status != "doubts" or not seen:
            continue
        spots = [s for s in q.segments if s.options]

        def text(spot: Segment, pick: int) -> str:
            return "".join(s.text or f" {s.options[pick if s is spot else 0]} " for s in q.segments)

        def gap(a: str, b: str) -> int:
            return sum(max(len(_tokens(o)) for o in s.options) for s in compare(a, b) if s.options)

        mate = min(seen, key=lambda t: gap(text(spots[0], 0), t))
        for s in spots:
            d = [gap(text(s, 0), mate), gap(text(s, 1), mate)]
            if d[0] != d[1]:
                s.votes = [2, 1] if d[0] < d[1] else [1, 2]
    return result


def read_photo(data: bytes, locale: str, genai: GenAIGateway) -> PhotoResult:
    images = prepare(data)
    with ThreadPoolExecutor(2) as pool:
        jobs = [pool.submit(genai.transcribe_page, img, i) for i, img in enumerate(images)]
        first, second = [j.result() for j in jobs]
    result = combine(first, second, locale)
    if any(q.status == "doubts" for q in result.questions):
        try:
            add_votes(result, genai.transcribe_page(images[0], 2))
        except GenAIError:
            pass  # the two readings and the question to the learner still stand
    return result
