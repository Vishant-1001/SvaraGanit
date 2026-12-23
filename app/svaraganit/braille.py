"""Unicode Braille: Bharati literary (hi/ta/en) and Nemeth mathematics for the supported SvaraAST subset, plus .brf output.

Rules are checked against liblouis tables and Speech Rule Engine output in the tests. A certified transcriber has not reviewed them.
"""

from __future__ import annotations

from typing import List

from .ast_engine import needs_group
from .lexicon import BRAILLE, clean_text
from .models import SvaraASTNode

_B, _N, _ND, _LATIN = BRAILLE["bharati"], BRAILLE["nemeth"], BRAILLE["nemeth_digits"], BRAILLE["latin"]
_VIRAMA = set(BRAILLE["virama"])


def _is_consonant(ch: str) -> bool:
    return "\u0915" <= ch <= "\u0939" or "\u0b95" <= ch <= "\u0bb9"


def _is_indic(ch: str) -> bool:
    return "\u0900" <= ch <= "\u0963" or "\u0b80" <= ch <= "\u0be5"


def _is_vowel_letter(ch: str) -> bool:
    return "\u0905" <= ch <= "\u0914" or "\u0b85" <= ch <= "\u0b94"


def text_to_bharati_braille_unicode(text: str) -> str:
    """Bharati Braille: halant cell before its consonant, one number sign per digit run, no unknown-character guessing beyond a full cell."""
    s = clean_text(text)
    out: List[str] = []
    i, number, inherent = 0, False, False
    while i < len(s):
        ch = s[i]
        if ch.isdigit() and ch.isascii():
            out.append(("" if number else BRAILLE["number_sign"]) + BRAILLE["digits"][int(ch)])
            number, inherent, i = True, False, i + 1
            continue
        if number and ch in ".," and i + 1 < len(s) and s[i + 1].isdigit():
            out.append("⠲" if ch == "." else "⠂")
            i += 1
            continue
        if number and ch.isascii() and "a" <= ch.lower() <= "j":
            out.append(BRAILLE["letter_sign"])  # otherwise 4a would read as 41
        number = False
        if ch.isspace():
            out.append("\n" if ch == "\n" else "⠀")
            inherent, i = False, i + 1
            continue
        conj = next((k for k in BRAILLE["conjuncts"] if s.startswith(k, i)), None)
        if conj or _is_consonant(ch):
            cell, i = (BRAILLE["conjuncts"][conj], i + len(conj)) if conj else (_B.get(ch, "⠿"), i + 1)
            if i < len(s) and s[i] == "\u093c":
                cell, i = BRAILLE["nukta"].get(ch, cell), i + 1
            if i < len(s) and s[i] in _VIRAMA:
                cell, i, inherent = "⠈" + cell, i + 1, False
            else:
                inherent = True
            out.append(cell)
            continue
        if inherent and _is_vowel_letter(ch):
            out.append(_B["अ"])  # कई is k-a-ii; without this cell it would read as की
        inherent = False
        if ch.isascii() and ch.isalpha():
            out.append((BRAILLE["capital"] if ch.isupper() else "") + _LATIN[ord(ch.lower()) - 97])
        else:
            out.append(_B.get(ch, "⠿"))
        i += 1
    return "".join(out)


class _Nemeth:
    def __init__(self) -> None:
        self.s = ""
        self.level = False  # a script was just written, so the next cell needs the baseline indicator

    def put(self, cells: str) -> None:
        if self.level and cells[0] != _N["space"]:
            self.s += _N["base"]
        self.level = False
        self.s += cells

    def number(self, text: str) -> None:
        t = self.s
        start = not t or t[-1] == "⠀" or (t[-1] == _N["minus"] and (len(t) == 1 or t[-2] == "⠀"))
        body = "".join(_N["decimal"] if c == "." else _ND[int(c)] for c in text)
        self.put((BRAILLE["number_sign"] if start else "") + body)

    def letters(self, name: str) -> None:
        self.put("".join((BRAILLE["capital"] if c.isupper() else "") + (_LATIN[ord(c.lower()) - 97] if c.isalpha() else _ND[int(c)]) for c in name))


def _frac_depth(n: SvaraASTNode) -> int:
    d = max((_frac_depth(c) for c in n.children), default=0)
    return d + 1 if n.kind == "div" else d


def ast_to_nemeth_unicode_preview(node: SvaraASTNode) -> str:
    """Nemeth transcription of one line."""
    o = _Nemeth()

    def group(n: SvaraASTNode, yes: bool) -> None:
        if yes:
            o.put(_N["open"])
        walk(n)
        if yes:
            o.put(_N["close"])

    def walk(n: SvaraASTNode) -> None:
        k, c = n.kind, n.children
        if k == "num":
            o.number(n.value or "0")
        elif k == "sym":
            base, _, sub = (n.value or "").partition("_")
            if base == "angle" and sub:
                o.put("⠫⠪⠀")
                o.letters(sub)
            else:
                o.letters(base)
                if sub.isdigit():
                    o.put("".join(_ND[int(d)] for d in sub))
                elif sub:
                    o.put(_N["sub"])
                    o.letters(sub)
                    o.level = True
        elif k == "neg":
            o.put(_N["minus"])
            group(c[0], needs_group("neg", c[0], 0))
        elif k == "pow":
            group(c[0], needs_group("pow", c[0], 0))
            o.put(_N["sup"])
            walk(c[1])
            o.level = True
        elif k == "div":
            p = _N["complex"] * (_frac_depth(n) - 1)
            o.put(p + _N["frac_open"])
            walk(c[0])
            o.put(p + _N["frac_over"])
            walk(c[1])
            o.put(p + _N["frac_close"])
        elif k == "mul":
            for i, x in enumerate(c):
                if i:
                    o.put(_N["dot"])
                group(x, needs_group("mul", x, i) and x.kind != "div")
        elif k == "add":
            group(c[0], c[0].kind == "add")
            for i, x in enumerate(c[1:], 1):
                if x.kind == "neg" and x.value != "paren":
                    o.put(_N["minus"])
                    group(x.children[0], needs_group("neg", x.children[0], 0))
                else:
                    o.put(_N["plus"])
                    group(x, needs_group("add", x, i))
        elif k == "eq":
            walk(c[0])
            o.put("⠀" + _N["equals"] + "⠀")
            walk(c[1])

    walk(node)
    return o.s


def to_brf(unicode_braille: str, width: int = 40, page: int = 25) -> str:
    """North American ASCII Braille with 40-cell lines and 25-line pages."""
    lines: List[str] = []
    for raw in unicode_braille.split("\n"):
        line = "".join(BRAILLE["brf"][ord(c) - 0x2800] if 0x2800 <= ord(c) <= 0x283F else " " for c in raw)
        while len(line) > width:
            cut = line.rfind(" ", 0, width + 1)
            cut = cut if cut > 0 else width
            lines.append(line[:cut].rstrip())
            line = "  " + line[cut:].lstrip()
        lines.append(line.rstrip())
    return "\r\n".join(("\f" if i and i % page == 0 else "") + x for i, x in enumerate(lines)) + "\r\n"
