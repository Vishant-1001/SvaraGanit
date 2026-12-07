"""Symbol-constrained vernacular spoken-math parser, SymPy buggy-rule classifier, and Answer-Redaction Scrubber."""

from __future__ import annotations

import re
from typing import Dict, List, Optional, Tuple
import sympy as sp

from .models import ASTIntent, LocaleCode, ScaffoldStage


def _wb(pattern_inner: str) -> str:
    """Unicode-safe token boundary for Devanagari/Tamil matras (Mc/Mn marks break ASCII/\\w \\b!)."""
    return rf"(?:(?<=^)|(?<=[\s=()+\-*/]))(?:{pattern_inner})(?:(?=$)|(?=[\s=()+\-*/]))"


_SPOKEN_TOKEN_MAP: List[Tuple[str, str]] = [
    # Devanagari & Hinglish spoken math normalizations (matra-safe boundaries)
    (_wb(r"एक\s+बटा|ek\s+bata|one\s+over|one\s+by"), "1/"),
    (_wb(r"दो\s+बटा|do\s+bata|two\s+over"), "2/"),
    (_wb(r"तीन\s+बटा|teen\s+bata|three\s+over"), "3/"),
    (_wb(r"बटा|bata|over|divided\s+by|கீழ்|keezh"), "/"),
    (_wb(r"जमा|धन|jama|plus|கூட்டல்|koottal"), "+"),
    (_wb(r"घटा|ऋण|ghata|minus|கழித்தல்|kazhithal"), "-"),
    (_wb(r"गुणा|गुना|guna|times|into|பெருக்கல்|perukkal"), "*"),
    (_wb(r"बराबर|barabar|equals|is\s+equal\s+to|சமம்|samam"), "="),
    (_wb(r"का\s+वर्ग|squared|square|வர்க்கம்"), "**2"),
    # Spoken numerals (Hindi, Hinglish, Tamil, English)
    (_wb(r"शून्य|shunya|zero|பூஜ்ஜியம்"), "0"),
    (_wb(r"एक|ek|one|ஒன்று|onru"), "1"),
    (_wb(r"दो|do|two|இரண்டு|irandu"), "2"),
    (_wb(r"तीन|teen|three|மூன்று|moonru"), "3"),
    (_wb(r"चार|chaar|char|four|நான்கு|naangu"), "4"),
    (_wb(r"पाँच|पांच|paanch|five|ஐந்து|aindhu"), "5"),
    (_wb(r"छह|छः|chhah|chhe|six|ஆறு|aaru"), "6"),
    (_wb(r"आठ|aath|eight|எட்டு|ettu"), "8"),
    (_wb(r"नौ|nau|nine|ஒன்பது"), "9"),
    (_wb(r"दस|das|ten|பத்து"), "10"),
    (_wb(r"बारह|barah|twelve|பன்னிரண்டு|pannirandu"), "12"),
    (_wb(r"अठारह|atharah|eighteen|பதினெட்டு"), "18"),
]


class OutOfSymbolTableError(ValueError):
    """Raised when a spoken or typed step introduces hallucinated symbols absent from the problem."""


def normalize_vernacular_math_utterance(utterance: str, allowed_symbols: List[str]) -> ASTIntent:
    """
    Convert code-mixed Hindi/Hinglish, Tamil/Tanglish, or English spoken math into a symbol-validated ASTIntent.
    """
    text = utterance.strip()
    lower = text.lower()

    # Check high-level structural commands first
    if re.search(r"\b(invert\s+both\s+sides|पलट|ulta\s+karo|தலைகீழ்)\b", lower):
        return ASTIntent(action="INVERT_BOTH_SIDES", readback_text="Invert both sides — confirm?")

    norm = text
    # Canonicalize spoken symbol aliases (e.g., "R p" -> "R_p", "R 1" -> "R_1")
    for sym in sorted(allowed_symbols, key=len, reverse=True):
        if "_" in sym:
            base, sub = sym.split("_", 1)
            pattern = rf"\b{re.escape(base)}\s*_?\s*{re.escape(sub)}\b"
            norm = re.sub(pattern, sym, norm, flags=re.IGNORECASE)
        else:
            norm = re.sub(rf"\b{re.escape(sym)}\b", sym, norm, flags=re.IGNORECASE)

    for pat, repl in _SPOKEN_TOKEN_MAP:
        norm = re.sub(pat, f" {repl} ", norm, flags=re.IGNORECASE)

    # Strip conversational filler words while preserving math tokens and identifiers (matra-safe)
    norm = re.sub(_wb(r"को|का|सीधा|जोड़ो|हल|करो|ओम|ohm|ohms|please|write|step"), " ", norm, flags=re.IGNORECASE)
    # Collapse "/ 6" or "1 / R_p" -> "1/6" or "1/R_p"
    norm = re.sub(r"([A-Za-z0-9_]+)\s*/\s*([A-Za-z0-9_]+)", r"\1/\2", norm)
    norm = re.sub(r"\s+", " ", norm).strip()

    # Check if any non-ASCII unparsed script words remain
    leftover_indic = re.findall(r"[\u0900-\u097F\u0B80-\u0BFF]+", norm)
    if leftover_indic:
        raise OutOfSymbolTableError(f"Unrecognized spoken token(s): {leftover_indic}")

    # Enforce strict Symbol-Table Guard (fixes ICLR 2026 S2L ASR hallucination)
    found_identifiers = set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", norm))
    illegal = found_identifiers - set(allowed_symbols)
    if illegal:
        raise OutOfSymbolTableError(
            f"Unrecognized symbol(s) {sorted(illegal)} not in problem symbol table {allowed_symbols}"
        )

    return ASTIntent(
        action="COMMIT_EXPRESSION",
        operand_expr=norm,
        readback_text=f"{norm} — confirm?",
    )


def _to_sympy_eq(expr_str: str, allowed_symbols: List[str], evaluate: bool = True) -> Tuple[sp.Expr, sp.Expr]:
    locs = {s: sp.Symbol(s, positive=True) for s in allowed_symbols}
    lhs_s, rhs_s = [p.strip() for p in expr_str.split("=", 1)]
    return (
        sp.sympify(lhs_s, locals=locs, evaluate=evaluate),
        sp.sympify(rhs_s, locals=locs, evaluate=evaluate),
    )


def check_step_and_diagnose_misconception(
    prev_expr: str,
    next_expr: str,
    allowed_symbols: List[str],
    parallel_resistors: Optional[Tuple[float, float]] = None,
) -> Tuple[bool, Optional[str]]:
    """
    Deterministically check whether `next_expr` is algebraically implied by / equivalent to `prev_expr`,
    or classify specific secondary STEM misconceptions using SymPy.
    """
    p_lhs, p_rhs = _to_sympy_eq(prev_expr, allowed_symbols, evaluate=True)
    n_lhs, n_rhs = _to_sympy_eq(next_expr, allowed_symbols, evaluate=True)
    p_lhs_raw, p_rhs_raw = _to_sympy_eq(prev_expr, allowed_symbols, evaluate=False)

    prev_diff = sp.simplify(p_lhs - p_rhs)
    next_diff = sp.simplify(n_lhs - n_rhs)

    # Check if next_diff == 0 shares the exact solution locus with prev_diff == 0 (non-zero rational multiple / reciprocal)
    if prev_diff == 0 and next_diff == 0:
        return True, None

    if prev_diff != 0 and next_diff != 0:
        ratio = sp.simplify(sp.together(prev_diff) / sp.together(next_diff))
        free_vars = prev_diff.free_symbols.union(next_diff.free_symbols)
        if not ratio.free_symbols.intersection(free_vars) and ratio != 0:
            return True, None
        # Also check reciprocal equivalence: 1/A = 1/B <=> A = B
        if p_lhs != 0 and p_rhs != 0:
            inv_diff = sp.simplify((1 / p_lhs) - (1 / p_rhs))
            inv_ratio = sp.simplify(sp.together(inv_diff) / sp.together(next_diff))
            if not inv_ratio.free_symbols.intersection(free_vars) and inv_ratio != 0:
                return True, None

    # Deterministic Buggy-Rule Perturbation Classifier
    # Buggy Rule 1: PARALLEL_SERIES_CONFUSION (adding parallel resistors R_p = R1 + R2 instead of 1/R_p = 1/R1 + 1/R2)
    if parallel_resistors is not None:
        r1, r2 = parallel_resistors
        if sp.simplify(n_rhs - (r1 + r2)) == 0 or sp.simplify(n_lhs - (r1 + r2)) == 0:
            return False, "PARALLEL_SERIES_CONFUSION"

    # Buggy Rule 2: RECIPROCAL_INVERSION_OMITTED (1/R_p = k => student writes R_p = k instead of R_p = 1/k)
    if p_lhs.is_Pow and p_lhs.args[1] == -1:
        base_sym = p_lhs.args[0]
        if n_lhs == base_sym and sp.simplify(n_rhs - p_rhs) == 0 and sp.simplify(p_rhs - 1) != 0:
            return False, "RECIPROCAL_INVERSION_OMITTED"

    # Buggy Rule 3: FRACTION_DENOMINATOR_ADD_ERROR (1/a + 1/b => 2/(a+b) or 1/(a+b) on un-simplified AST)
    if isinstance(p_rhs_raw, sp.Add) and len(p_rhs_raw.args) == 2:
        dens = [sp.fraction(sp.sympify(arg))[1] for arg in p_rhs_raw.args]
        nums = [sp.fraction(sp.sympify(arg))[0] for arg in p_rhs_raw.args]
        if all(d != 1 for d in dens):
            naive_add_1 = sum(nums) / sum(dens)
            naive_add_2 = sp.Integer(1) / sum(dens)
            if sp.simplify(n_rhs - naive_add_1) == 0 or sp.simplify(n_rhs - naive_add_2) == 0:
                return False, "FRACTION_DENOMINATOR_ADD_ERROR"

    # Buggy Rule 4: SIGN_FLIP_ERROR (moving term across '=' without flipping sign: ax + b = c => ax = c + b)
    if isinstance(p_lhs_raw, sp.Add):
        for term in p_lhs_raw.args:
            rem = sp.simplify(p_lhs - term)
            if sp.simplify(n_lhs - rem) == 0 and sp.simplify(n_rhs - (p_rhs + term)) == 0 and term != 0:
                return False, "SIGN_FLIP_ERROR"

    return False, "GENERAL_NON_EQUIVALENT_STEP"


_HINT_TEMPLATES: Dict[str, Dict[str, str]] = {
    "PARALLEL_SERIES_CONFUSION": {
        "en": "Notice the junction splits into parallel branches. Do parallel resistors add directly, or do we sum their reciprocals 1 over R?",
        "hi": "ध्यान दें: संधि पर समानांतर शाखाएँ हैं। समानांतर प्रतिरोध में सीधा जोड़ते हैं या व्युत्क्रम एक बटा R जोड़ते हैं?",
        "ta": "கவனிக்கவும்: இது பக்க இணைப்பு. மின்தடைகளை நேராகக் கூட்ட வேண்டுமா அல்லது தலைகீழ் 1/R கூட்ட வேண்டுமா?",
    },
    "RECIPROCAL_INVERSION_OMITTED": {
        "en": "Your previous left side was 1 over the variable. To isolate the variable itself, remember to invert both sides.",
        "hi": "पिछले चरण में बाएँ पक्ष में एक बटा चर था। चर निकालने के लिए दोनों पक्षों को पलटिए।",
        "ta": "முந்தைய படியில் இடது பக்கம் 1/மாறி இருந்தது. மாறியைப் பெற இரு பக்கங்களையும் தலைகீழாக மாற்றவும்.",
    },
    "FRACTION_DENOMINATOR_ADD_ERROR": {
        "en": "Check your denominators: before adding two fractions with different denominators, find their common denominator first.",
        "hi": "हर की जाँच करें: अलग-अलग हर वाली भिन्नों को जोड़ने से पहले लघुत्तम समापवर्त्य (LCM) लें।",
        "ta": "பகுதிகளைச் சரிபார்க்கவும்: வெவ்வேறு பகுதி கொண்ட பின்னங்களைக் கூட்டும் முன் பொதுப் பகுதியை (LCM) காண்க.",
    },
    "SIGN_FLIP_ERROR": {
        "en": "Check the sign of the moved term: subtracting from both sides flips plus to minus across equals.",
        "hi": "चिह्न की जाँच करें: बराबर के दूसरी ओर ले जाने पर धन चिह्न ऋण में बदलता है।",
        "ta": "குறியைச் சரிபார்க்கவும்: சமக்குறிக்கு மறுபக்கம் செல்லும்போது கூட்டல் கழித்தலாக மாறும்.",
    },
    "GENERAL_NON_EQUIVALENT_STEP": {
        "en": "This step changes the value of the equation. Re-check the operation applied to both sides.",
        "hi": "यह चरण समीकरण का मान बदल रहा है। दोनों पक्षों पर की गई संक्रिया फिर जाँचें।",
        "ta": "இந்தப் படி சமன்பாட்டின் மதிப்பை மாற்றுகிறது. இரு பக்கச் செயல்பாட்டைச் சரிபார்க்கவும்.",
    },
}


def scrub_answer_leakage(hint_text: str, forbidden_answer_tokens: List[str], locale: LocaleCode) -> str:
    """
    Programmatic Zero-Answer-Leakage Gate: blocks any hint string (template or LLM) containing the final answer.
    """
    cleaned = hint_text
    for tok in forbidden_answer_tokens:
        if not tok:
            continue
        pat = rf"(?<![A-Za-z0-9_]){re.escape(tok.strip())}(?![A-Za-z0-9_])"
        if re.search(pat, cleaned, flags=re.IGNORECASE):
            # Replace leaked hint immediately with safe structural fallback
            return _HINT_TEMPLATES["GENERAL_NON_EQUIVALENT_STEP"][locale.value]
    return cleaned


def generate_answer_blind_hint(
    misconception_code: str,
    locale: LocaleCode,
    forbidden_answer_tokens: List[str],
    candidate_llm_hint: Optional[str] = None,
) -> str:
    base = candidate_llm_hint or _HINT_TEMPLATES.get(
        misconception_code, _HINT_TEMPLATES["GENERAL_NON_EQUIVALENT_STEP"]
    )[locale.value]
    return scrub_answer_leakage(base, forbidden_answer_tokens, locale)


def advance_guidance_fading_stage(
    current_stage: ScaffoldStage, consecutive_unassisted_passes: int
) -> ScaffoldStage:
    """Sweller 3-Stage Guidance Fading progression (learner may always manually override)."""
    if consecutive_unassisted_passes >= 2:
        if current_stage == ScaffoldStage.WORKED_EXAMPLE:
            return ScaffoldStage.GUIDED_COMPLETION
        if current_stage == ScaffoldStage.GUIDED_COMPLETION:
            return ScaffoldStage.INDEPENDENT
    return current_stage
