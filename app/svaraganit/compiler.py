"""Problem import: prose, table (JSON/HTML/Markdown/CSV), PNG/JPEG, SVG, or HTML with MathML -> validated SvaraPack."""

from __future__ import annotations

import base64
import binascii
import hashlib
import io
import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from typing import Any, Dict, List, Literal, Optional

import numpy as np
from PIL import Image
from pydantic import BaseModel, Field

from .ast_engine import UnsafeExpressionError, parse_equation_to_ast, symbols_in, unparse
from .diagrams import ImageError, compile_diagram, image_from_bytes
from .extractors import extract_equations, extract_prose_givens
from .genai_gateway import LIVE, OFFLINE, GenAIError, GenAIGateway
from .models import DomainKind, LocaleCode, MSEGScene, SvaraPack, VerificationTier
from .tables import compile_data_table
from .verification import as_values, scope_issue


class CompileError(ValueError):
    def __init__(self, message: str, code: str) -> None:
        super().__init__(message)
        self.code = code


class ImportRequest(BaseModel):
    title: str = Field(default="", max_length=200)
    locale: LocaleCode = LocaleCode.EN
    domain: Literal["auto", "algebra", "dc_circuit", "planar_geometry", "data_table"] = "auto"
    problem_text: str = Field(default="", max_length=8000)
    first_line: Optional[str] = Field(default=None, max_length=256)
    table_text: Optional[str] = Field(default=None, max_length=60_000)
    svg_text: Optional[str] = Field(default=None, max_length=200_000)
    image_base64: Optional[str] = Field(default=None, max_length=5_700_000)
    html_text: Optional[str] = Field(default=None, max_length=200_000)
    use_genai: bool = False


class CompileResult(BaseModel):
    pack: Optional[SvaraPack] = None
    tier: VerificationTier
    needs_first_line: bool = False
    suggested_lines: List[str] = Field(default_factory=list)
    alternatives: List[Dict[str, Any]] = Field(default_factory=list)
    issues: List[str] = Field(default_factory=list)
    provenance: List[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------- MathML
def mathml_to_text(el: ET.Element) -> str:
    """Linear text for the supported presentation MathML subset. Unknown elements are refused."""
    tag = el.tag.split("}")[-1]
    kids = list(el)
    text = (el.text or "").strip()

    def group(s: str) -> str:
        return s if re.fullmatch(r"\w+(\.\w+)?", s) else f"({s})"

    if tag == "semantics":
        return mathml_to_text(kids[0])
    if tag in ("math", "mrow", "mstyle", "mpadded", "mtd"):
        out = ""
        for k in kids:
            if k.tag.split("}")[-1] in ("annotation", "annotation-xml"):
                continue
            part = mathml_to_text(k)
            if out and part and re.match(r"[\w(]", part) and re.search(r"[\w)]$", out):
                out += "*"  # invisible times
            out += part
        return out
    if tag == "mi":
        if not re.fullmatch(r"[A-Za-z]", text):
            raise CompileError(f"The symbol {text!r} in the MathML is not supported.", "UNSUPPORTED_MATHML")
        return text
    if tag == "mn":
        return text.replace(",", "")
    if tag == "mo":
        t = {"\u2062": "*", "⋅": "*", "·": "*", "×": "*", "−": "-", "÷": "/", "\u2061": ""}.get(text, text)
        if t not in ("*", "-", "/", "+", "=", "(", ")", "[", "]", ""):
            raise CompileError(f"The operator {text!r} in the MathML is not supported.", "UNSUPPORTED_MATHML")
        return t
    if tag == "mfrac" and len(kids) == 2:
        return f"({group(mathml_to_text(kids[0]))}/{group(mathml_to_text(kids[1]))})"
    if tag == "msup" and len(kids) == 2:
        return f"{group(mathml_to_text(kids[0]))}^{group(mathml_to_text(kids[1]))}"
    if tag == "msub" and len(kids) == 2:
        base, sub = mathml_to_text(kids[0]), mathml_to_text(kids[1])
        if re.fullmatch(r"[A-Za-z]", base) and re.fullmatch(r"\w+", sub):
            return f"{base}_{sub}"
    if tag == "mfenced":
        return "(" + "".join(mathml_to_text(k) for k in kids) + ")"
    if tag == "mspace":
        return ""
    raise CompileError(f"The MathML element <{tag}> is not supported.", "UNSUPPORTED_MATHML")


class _HTMLSplit(HTMLParser):
    """Visible prose, the first <table> and every <math> from an HTML fragment. Scripts and styles are dropped."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.prose: List[str] = []
        self.table = ""
        self.maths: List[str] = []
        self.stack: List[str] = []
        self.cur = ""

    def _where(self) -> str:
        return next((t for t in reversed(self.stack) if t in ("script", "style", "math", "table")), "")

    def handle_starttag(self, tag: str, attrs: Any) -> None:
        if tag in ("script", "style", "math", "table"):
            self.stack.append(tag)
            if tag == "math":
                self.cur = ""
        if "math" in self.stack:
            self.cur += f"<{tag}>"
        elif self._where() == "table":
            self.table += "<" + tag + "".join(f' {k}="{int(v)}"' for k, v in attrs if k in ("rowspan", "colspan") and v and v.isdigit()) + ">"
        elif tag in ("p", "br", "div", "li"):
            self.prose.append("\n")

    def handle_startendtag(self, tag: str, attrs: Any) -> None:
        if "math" in self.stack:
            self.cur += f"<{tag}/>"

    def handle_endtag(self, tag: str) -> None:
        if "math" in self.stack:
            self.cur += f"</{tag}>"
            if tag == "math":
                self.maths.append(self.cur)
        elif self._where() == "table":
            self.table += f"</{tag}>"
        if tag in ("script", "style", "math", "table") and tag in self.stack:
            while self.stack.pop() != tag:
                pass

    def handle_data(self, data: str) -> None:
        w = self._where()
        esc = data.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        if w == "math":
            self.cur += esc
        elif w == "table":
            self.table += esc
        elif not w:
            self.prose.append(data)


def split_html(text: str) -> tuple[str, Optional[str], List[str]]:
    p = _HTMLSplit()
    p.feed(text)
    p.close()
    eqs = []
    for m in p.maths:
        try:
            eqs.append(mathml_to_text(ET.fromstring(m)))
        except ET.ParseError as exc:
            raise CompileError("The MathML is not well formed.", "UNSUPPORTED_MATHML") from exc
    return " ".join("".join(p.prose).split()), p.table or None, eqs


# ---------------------------------------------------------------------------- compile
def _guess_domain(req: ImportRequest, text: str) -> DomainKind:
    if req.table_text:
        return "data_table"
    if re.search(r"triangle|angle|त्रिभुज|कोण|முக்கோண|[∠△]", text, re.I):
        return "planar_geometry"
    if re.search(r"resist|circuit|ohm|battery|प्रतिरोध|परिपथ|ओम|மின்தடை|மின்சுற்று|ஓம்|Ω", text, re.I) or ((req.svg_text or req.image_base64) and re.search(r"\bR_?\d", text)):
        return "dc_circuit"
    return "algebra"


def _png(gray: np.ndarray) -> bytes:
    buf = io.BytesIO()
    Image.fromarray((np.clip(gray, 0, 1) * 255).astype("uint8")).save(buf, "PNG")
    return buf.getvalue()


def compile_import(req: ImportRequest, genai: GenAIGateway) -> CompileResult:
    text, table_text = req.problem_text, req.table_text
    issues: List[str] = []
    prov = [OFFLINE]
    lines: List[str] = []
    if req.html_text:
        prose, tbl, eqs = split_html(req.html_text)
        text = f"{text}\n{prose}".strip()
        table_text = table_text or tbl
        lines += eqs
    if not (text or table_text or req.svg_text or req.image_base64 or req.first_line or lines):
        raise CompileError("Add some text, a table or a diagram first.", "EMPTY")
    req = req.model_copy(update={"table_text": table_text})
    domain = _guess_domain(req, text) if req.domain == "auto" else req.domain
    givens = extract_prose_givens(text)
    lines += extract_equations(text)
    symbols: List[str] = list(givens.symbols)
    relations: List[str] = []
    scene = table = None
    alternatives: List[Dict[str, Any]] = []
    pid = "import_" + hashlib.sha256(repr((text, table_text, req.svg_text, (req.image_base64 or "")[:4000], len(req.image_base64 or ""))).encode()).hexdigest()[:16]
    title = req.title.strip() or (text.strip().split("\n")[0][:80] if text.strip() else "Imported problem")
    want_ai = req.use_genai and genai.live_api_available

    if table_text:
        table = compile_data_table(pid, title, table_text)
        issues += table.issues
        if table.verification_tier == VerificationTier.TIER_3_ABSTAINED:
            return CompileResult(tier=table.verification_tier, issues=issues, provenance=prov)
        domain = "data_table"
    if req.svg_text or req.image_base64:
        if domain not in ("dc_circuit", "planar_geometry"):
            raise CompileError("Only circuit and triangle diagrams are supported. Choose the diagram type.", "UNSUPPORTED_DIAGRAM")
        gray = None
        if not req.svg_text:
            try:
                gray = image_from_bytes(base64.b64decode(re.sub(r"^data:[\w/+.-]+;base64,", "", req.image_base64 or ""), validate=True))
            except binascii.Error as exc:
                raise CompileError("The image data is not valid.", "BAD_IMAGE") from exc
        proposal: Optional[MSEGScene] = None
        if want_ai and gray is not None:
            try:
                proposal = genai.propose_scene(pid, domain, text, _png(gray))
                prov.append(LIVE)
            except GenAIError as exc:
                issues.append(f"GENAI_{exc.code}")
        res = compile_diagram(pid, domain, givens, gray=gray, svg=req.svg_text, proposal=proposal)
        scene, alternatives = res.scene, res.alternatives
        issues += scene.discordance_reasons
        if scene.verification_tier == VerificationTier.TIER_3_ABSTAINED:
            return CompileResult(tier=scene.verification_tier, issues=issues, provenance=prov)
        relations += res.equations
        symbols += res.new_symbols + [e.symbol for e in scene.edges if e.symbol and e.kind != "segment"]
        for e in scene.edges:  # values read from vector labels
            if e.symbol and e.numeric_value is not None and e.kind != "segment":
                givens.symbols.setdefault(e.symbol, e.numeric_value)
        lines = res.equations + [x for a in alternatives for x in a["equations"][:1]] + lines
    elif domain == "planar_geometry" and givens.expected_angle_sum_deg:
        m = re.search(r"(?:triangle|त्रिभुज|முக்கோணம்|△)\s*([A-Z]{3})", givens.source_text)
        names = sorted(m.group(1)) if m else ["A", "B", "C"]
        lines.append(" + ".join(f"angle_{n}" for n in names) + " = 180")

    ai_drafted = False
    if want_ai and text and not lines and not table and not req.first_line:
        try:
            draft = genai.propose_problem(text)
            if draft:
                lines.append(draft["equation"])
                ai_drafted = True
                prov.append(LIVE)
                issues.append("AI_DRAFTED_EQUATION")
        except GenAIError as exc:
            issues.append(f"GENAI_{exc.code}")

    good: List[str] = []
    for ln in lines:
        try:
            ast = parse_equation_to_ast(ln)
            if ast.kind == "eq" and symbols_in(ast) and unparse(ast) not in good:
                good.append(unparse(ast))
        except UnsafeExpressionError:
            continue
    first = (req.first_line or "").strip() or (good[0] if good and not (alternatives or table) else "")
    tiers = [x.verification_tier for x in (scene, table) if x]
    tier = VerificationTier.TIER_2_DISCLOSED_AMBIGUITY if VerificationTier.TIER_2_DISCLOSED_AMBIGUITY in tiers or ai_drafted else VerificationTier.TIER_1_VERIFIED
    if not first and not table:
        return CompileResult(tier=VerificationTier.TIER_2_DISCLOSED_AMBIGUITY, needs_first_line=True, suggested_lines=good, alternatives=alternatives, issues=issues + ["NO_EQUATION_FOUND"], provenance=prov)
    placeholder = "P = 0"  # a table has no first line until the learner builds one from its cells
    try:
        ast = parse_equation_to_ast(first or placeholder)
    except UnsafeExpressionError as exc:
        raise CompileError(str(exc), exc.code) from exc
    if ast.kind != "eq":
        raise CompileError("The first line needs an equals sign.", "NEEDS_EQUATION")
    if domain == "algebra" and not (scene or table):
        written = [ast] if req.first_line else [ast, *(parse_equation_to_ast(x) for x in good)]
        why = scope_issue(written, as_values(givens.symbols))
        if why:
            raise CompileError("SvaraGanit works on one equation with one unknown and one answer.", why)
    allowed = list(dict.fromkeys([*symbols_in(ast), *symbols, *(s for r in relations for s in symbols_in(parse_equation_to_ast(r)))]))
    known = {s: v for s, v in givens.symbols.items() if s in allowed}
    pack = SvaraPack(pack_id=pid, title=title, problem_statement=text, domain=domain, locale=req.locale, allowed_symbols=allowed, prose_givens=known, initial_expression=unparse(ast), initial_ast=ast,
                     scene=scene, data_table=table, relations=relations, source_note=" ".join(prov))
    return CompileResult(pack=pack, tier=tier, needs_first_line=not first, suggested_lines=good, alternatives=alternatives, issues=issues, provenance=prov)
