"""Full-range trilingual spoken-math parser, Given-aware SymPy 8-rule misconception classifier, and Trilingual/Rational Answer-Redaction Scrubber."""

from __future__ import annotations

from fractions import Fraction
import re
from typing import Dict, List, Optional, Set, Tuple
import sympy as sp

from .models import ASTIntent, LocaleCode, ScaffoldStage


def _wb(pattern_inner: str) -> str:
    """Unicode-safe token boundary for Devanagari/Tamil matras & sentence punctuation (!, ?, danda ।)."""
    delim = r"[\s=()+\-*/.,!?;:'\"\u0964\u0965\[\]]"
    return rf"(?:(?<=^)|(?<={delim}))(?:{pattern_inner})(?:(?=$)|(?={delim}))"


# Full atomic spoken-numeral lexicon across Hindi, Hinglish, Tamil, Tanglish, and English (Fixes FGA-04 missing '7' etc.!)
_UNIT_NUM_WORDS: Dict[str, int] = {
    # 0..20
    "शून्य": 0, "सिफर": 0, "shunya": 0, "zero": 0, "பூஜ்ஜியம்": 0, "poojyam": 0,
    "एक": 1, "ek": 1, "one": 1, "ஒன்று": 1, "onru": 1,
    "दो": 2, "do": 2, "two": 2, "இரண்டு": 2, "irandu": 2,
    "तीन": 3, "teen": 3, "three": 3, "மூன்று": 3, "moonru": 3,
    "चार": 4, "chaar": 4, "char": 4, "four": 4, "நான்கு": 4, "naangu": 4,
    "पाँच": 5, "पांच": 5, "paanch": 5, "panch": 5, "five": 5, "ஐந்து": 5, "aindhu": 5,
    "छह": 6, "छः": 6, "chhah": 6, "chhe": 6, "six": 6, "ஆறு": 6, "aaru": 6,
    "सात": 7, "saat": 7, "seven": 7, "ஏழு": 7, "ezhu": 7,
    "आठ": 8, "aath": 8, "eight": 8, "எட்டு": 8, "ettu": 8,
    "नौ": 9, "nau": 9, "nine": 9, "ஒன்பது": 9, "onbadhu": 9,
    "दस": 10, "das": 10, "ten": 10, "பத்து": 10, "pathu": 10,
    "ग्यारह": 11, "gyarah": 11, "eleven": 11, "பதினொன்று": 11,
    "बारह": 12, "barah": 12, "twelve": 12, "பன்னிரண்டு": 12, "pannirandu": 12,
    "तेरह": 13, "terah": 13, "thirteen": 13, "பதின்மூன்று": 13,
    "चौदह": 14, "chaudah": 14, "fourteen": 14, "பதினான்கு": 14,
    "पंद्रह": 15, "पन्द्रह": 15, "pandrah": 15, "fifteen": 15, "பதினைந்து": 15,
    "सोलह": 16, "solah": 16, "sixteen": 16, "பதினாறு": 16,
    "सत्रह": 17, "satrah": 17, "seventeen": 17, "பதினேழு": 17,
    "अठारह": 18, "atharah": 18, "eighteen": 18, "பதினெட்டு": 18,
    "उन्नीस": 19, "unnis": 19, "nineteen": 19, "பத்தொன்பது": 19,
    "बीस": 20, "bees": 20, "twenty": 20, "இருபது": 20, "irubadhu": 20,
    # Common tens & Hindi compounds
    "पच्चीस": 25, "pachchis": 25, "चौबीस": 24, "chaubees": 24,
    "तीस": 30, "tees": 30, "thirty": 30, "முப்பது": 30,
    "पैंतीस": 35, " छत्तीस": 36, "छत्तीस": 36,
    "चालीस": 40, "chaalis": 40, "forty": 40, "நாற்பது": 40,
    "पैंतालीस": 45, "पचास": 50, "pachaas": 50, "fifty": 50, "ஐம்பது": 50,
    "साठ": 60, "saath": 60, "sixty": 60, "அறுபது": 60,
    "सत्तर": 70, "sattar": 70, "seventy": 70, "எழுபது": 70,
    "पचहत्तर": 75, "अस्सी": 80, "assi": 80, "eighty": 80, "எண்பது": 80,
    "नब्बे": 90, "nabbe": 90, "ninety": 90, "தொண்ணூறு": 90,
    "सौ": 100, "sau": 100, "hundred": 100, "நூறு": 100, "nooru": 100,
    "एक्सौअस्सी": 180,
    "हज़ार": 1000, "हजार": 1000, "hazaar": 1000, "thousand": 1000, "ஆயிரம்": 1000,
}

_FRACTIONAL_WORDS: Dict[str, str] = {
    "डेढ़": "1.5",
    "dedh": "1.5",
    "ढाई": "2.5",
    "dhai": "2.5",
    "सवा": "1.25",
    "आधा": "0.5",
    "aadha": "0.5",
}

_SCRIPT_DIGITS = str.maketrans("०१२३४५६७८९௦௧௨௩௪௫௬௭௮௯", "01234567890123456789")

_SPOKEN_OPERATOR_MAP: List[Tuple[str, str]] = [
    (_wb(r"का\s+वर्ग|squared|square|வர்க்கம்"), "**2"),
    (_wb(r"की\s+घात|to\s+the\s+power\s+of|to\s+the\s+power|power|அடுக்கு"), "**"),
    (_wb(r"बटा|bata|over|divided\s+by|by|கீழ்|keezh|வகுத்தல்"), "/"),
    (_wb(r"जमा|धन|जोड़|jama|plus|கூட்டல்|koottal"), "+"),
    (_wb(r"घटा|ऋण|माइनस|ghata|minus|கழித்தல்|kazhithal"), "-"),
    (_wb(r"गुणा|गुना|guna|times|into|multiplied\s+by|பெருக்கல்|perukkal"), "*"),
    (_wb(r"बराबर|barabar|equals|is\s+equal\s+to|equal\s+to|சமம்|samam"), "="),
]


class OutOfSymbolTableError(ValueError):
    """Raised when a spoken or typed step introduces hallucinated symbols absent from the problem."""


def _replace_spoken_numbers(text: str) -> str:
    """Convert Devanagari/Tamil script digits, fractional words, decimals, and compound number words into ASCII digits."""
    s = text.translate(_SCRIPT_DIGITS)

    # Fractional words ("डेढ़" -> "1.5")
    for fw, repl in sorted(_FRACTIONAL_WORDS.items(), key=lambda kv: len(kv[0]), reverse=True):
        s = re.sub(_wb(re.escape(fw)), repl, s, flags=re.IGNORECASE)

    # Replace individual number tokens first
    for word, val in sorted(_UNIT_NUM_WORDS.items(), key=lambda kv: len(kv[0]), reverse=True):
        w_clean = word.strip()
        s = re.sub(_wb(re.escape(w_clean)), str(val), s, flags=re.IGNORECASE)

    # Combine compound tens + units ("20 5" -> "25"), multipliers ("2 100" -> "200", "200 40" -> "240")
    changed = True
    while changed:
        changed = False
        # Multiplier: N 1000 or N 100 (where 1 <= N <= 99)
        m_mult = re.search(r"(?<![0-9.])([1-9][0-9]?)\s+(1000|100)(?![0-9.])", s)
        if m_mult:
            combined = int(m_mult.group(1)) * int(m_mult.group(2))
            s = s[: m_mult.start()] + str(combined) + s[m_mult.end() :]
            changed = True
            continue
        # Additive: hundreds + tens/units ("100 80" -> "180") or tens + units ("20 4" -> "24")
        m_add = re.search(r"(?<![0-9.])([1-9]00|[2-9]0)\s+([1-9][0-9]?)(?![0-9.])", s)
        if m_add and int(m_add.group(1)) > int(m_add.group(2)):
            combined = int(m_add.group(1)) + int(m_add.group(2))
            s = s[: m_add.start()] + str(combined) + s[m_add.end() :]
            changed = True
            continue

    # Spoken decimal point ("4 दशमलव 5" / "4 point 5" / "4 புள்ளி 5" -> "4.5")
    s = re.sub(
        r"([0-9]+)\s+(?:दशमलव|dashamlav|point|புள்ளி|pulli)\s+([0-9]+)",
        r"\1.\2",
        s,
        flags=re.IGNORECASE,
    )
    return s


def _extract_single_operand(fragment: str, allowed_symbols: List[str]) -> str:
    s = _replace_spoken_numbers(fragment)
    # Strip English SVO & Hindi/Hinglish/Tamil SOV command verbs/prepositions before scanning for the operand token!
    s = re.sub(
        _wb(
            r"subtract|add|divide|multiply|minus|plus|times|from|to|by|with|please|step|"
            r"ghatao|ghata|jodo|jama|bhaag|guna|karo|se|ko|mein"
        ),
        " ",
        s,
        flags=re.IGNORECASE,
    )
    for sym in sorted(allowed_symbols, key=len, reverse=True):
        if "_" in sym:
            base, sub = sym.split("_", 1)
            s = re.sub(rf"\b{re.escape(base)}\s*_?\s*{re.escape(sub)}\b", sym, s, flags=re.IGNORECASE)
        else:
            s = re.sub(rf"\b{re.escape(sym)}\b", sym, s, flags=re.IGNORECASE)
    m = re.search(r"([0-9]+(?:\.[0-9]+)?|[A-Za-z_][A-Za-z0-9_]*)", s)
    if not m:
        raise OutOfSymbolTableError(f"Could not extract valid operand from command: {fragment!r}")
    tok = m.group(1)
    if re.match(r"^[A-Za-z_]", tok) and tok not in allowed_symbols:
        raise OutOfSymbolTableError(f"Unrecognized symbol {tok!r} not in {allowed_symbols}")
    return tok


def normalize_vernacular_math_utterance(utterance: str, allowed_symbols: List[str]) -> ASTIntent:
    """
    Convert code-mixed Hindi/Hinglish, Tamil/Tanglish, or English spoken math into a symbol-validated ASTIntent.
    Supports both direct equation dictation AND two-sided structural operations (4-Tile voice parity).
    """
    text = utterance.strip()
    if not text:
        raise OutOfSymbolTableError("Empty spoken math utterance.")
    lower = text.lower()

    # 1. Structural Command: INVERT_BOTH_SIDES
    if re.search(r"(?:invert\s+both\s+sides|पलट|पलटो|ulta\s+karo|தலைகீழ்|தலைகீழாக)", lower):
        return ASTIntent(action="INVERT_BOTH_SIDES", readback_text="Invert both sides — confirm?")

    # 2. Structural Command: SUBSTITUTE_GIVEN
    if re.search(r"(?:substitute\s+given|substitute\s+values|मान\s+रखो|मान\s+रखिए|value\s+rakho|பிரதியிடு)", lower):
        target_sym: Optional[str] = None
        for sym in sorted(allowed_symbols, key=len, reverse=True):
            if re.search(rf"\b{re.escape(sym)}\b", text, flags=re.IGNORECASE):
                target_sym = sym
                break
        label = target_sym or "all known givens"
        return ASTIntent(
            action="SUBSTITUTE_GIVEN",
            target_symbol=target_sym,
            readback_text=f"Substitute {label} — confirm?",
        )

    # 3. Structural Two-Sided Operations ("subtract 4 from both sides" / "दोनों तरफ से चार घटाओ" / "இரு பக்கமும் நான்கு கழி")
    is_both_sides = bool(
        re.search(r"(?:both\s+sides|दोनों\s+पक्ष|दोनों\s+तरफ|dono\s+taraf|dono\s+side|இரு\s+பக்க)", lower)
    )
    if is_both_sides:
        num_norm = _replace_spoken_numbers(text)
        op_val = _extract_single_operand(
            re.sub(r"(?:both\s+sides|दोनों\s+पक्षों?|दोनों\s+तरफ|dono\s+taraf|dono\s+side|இரு\s+பக்க\S*)", " ", num_norm, flags=re.IGNORECASE),
            allowed_symbols,
        )
        if re.search(r"(?:subtract|minus|घटा|ghata|கழி)", lower):
            return ASTIntent(action="SUB_BOTH_SIDES", operand_expr=op_val, readback_text=f"Subtract {op_val} from both sides — confirm?")
        if re.search(r"(?:add|plus|जोड़|जमा|jodo|jama|கூட்டு|கூட்டல்)", lower):
            return ASTIntent(action="ADD_BOTH_SIDES", operand_expr=op_val, readback_text=f"Add {op_val} to both sides — confirm?")
        if re.search(r"(?:divide|भाग|bhaag|வகு)", lower):
            return ASTIntent(action="DIV_BOTH_SIDES", operand_expr=op_val, readback_text=f"Divide both sides by {op_val} — confirm?")
        if re.search(r"(?:multiply|गुणा|गुना|guna|பெருக்கு)", lower):
            return ASTIntent(action="MUL_BOTH_SIDES", operand_expr=op_val, readback_text=f"Multiply both sides by {op_val} — confirm?")

    # 4. Direct Spoken Equation / Expression Normalization
    norm = text
    for sym in sorted(allowed_symbols, key=len, reverse=True):
        if "_" in sym:
            base, sub = sym.split("_", 1)
            pattern = rf"\b{re.escape(base)}\s*_?\s*{re.escape(sub)}\b"
            norm = re.sub(pattern, sym, norm, flags=re.IGNORECASE)
        else:
            norm = re.sub(rf"\b{re.escape(sym)}\b", sym, norm, flags=re.IGNORECASE)

    norm = _replace_spoken_numbers(norm)
    for pat, repl in _SPOKEN_OPERATOR_MAP:
        norm = re.sub(pat, f" {repl} ", norm, flags=re.IGNORECASE)

    # Strip conversational filler words while preserving math tokens and identifiers
    norm = re.sub(
        _wb(r"को|का|के|से|में|सीधा|जोड़ो|हल|करो|ओम|ohm|ohms|ampere|volt|please|write|step|डिग्री|degree"),
        " ",
        norm,
        flags=re.IGNORECASE,
    )
    norm = re.sub(r"([A-Za-z0-9_.]+)\s*/\s*([A-Za-z0-9_.]+)", r"\1/\2", norm)
    norm = re.sub(r"([A-Za-z0-9_.]+)\s*\*\*\s*([0-9]+)", r"\1**\2", norm)
    norm = re.sub(r"\s+", " ", norm).strip()

    leftover_indic = re.findall(r"[\u0900-\u097F\u0B80-\u0BFF]+", norm)
    if leftover_indic:
        raise OutOfSymbolTableError(f"Unrecognized spoken token(s): {leftover_indic}")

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
    from .ast_engine import sanitize_math_expression

    cleaned = sanitize_math_expression(expr_str, allowed_symbols=allowed_symbols)
    locs = {s: sp.Symbol(s, positive=True) for s in allowed_symbols}
    if "=" not in cleaned:
        raise ValueError(f"Equation step must contain '=': {expr_str}")
    lhs_s, rhs_s = [p.strip() for p in cleaned.split("=", 1)]
    return (
        sp.sympify(lhs_s, locals=locs, evaluate=evaluate),
        sp.sympify(rhs_s, locals=locs, evaluate=evaluate),
    )


def _are_diffs_locus_equivalent(prev_diff: sp.Expr, next_diff: sp.Expr, p_lhs: sp.Expr, p_rhs: sp.Expr) -> bool:
    if prev_diff == 0 and next_diff == 0:
        return True
    if prev_diff != 0 and next_diff != 0:
        ratio = sp.simplify(sp.together(prev_diff) / sp.together(next_diff))
        free_vars = prev_diff.free_symbols.union(next_diff.free_symbols)
        if not ratio.free_symbols.intersection(free_vars) and ratio != 0:
            return True
        if p_lhs != 0 and p_rhs != 0:
            inv_diff = sp.simplify((1 / p_lhs) - (1 / p_rhs))
            inv_ratio = sp.simplify(sp.together(inv_diff) / sp.together(next_diff))
            if not inv_ratio.free_symbols.intersection(free_vars) and inv_ratio != 0:
                return True
    return False


def check_step_and_diagnose_misconception(
    prev_expr: str,
    next_expr: str,
    allowed_symbols: List[str],
    parallel_resistors: Optional[Tuple[float, float]] = None,
    prose_givens: Optional[Dict[str, float]] = None,
    di_base_and_final: Optional[Tuple[float, float]] = None,
) -> Tuple[bool, Optional[str]]:
    """
    Deterministically verify whether `next_expr` is algebraically implied by `prev_expr`
    (including valid substitution of `prose_givens`! Fixes FGA-03) or classify 8 STEM/DI misconceptions.
    """
    p_lhs, p_rhs = _to_sympy_eq(prev_expr, allowed_symbols, evaluate=True)
    n_lhs, n_rhs = _to_sympy_eq(next_expr, allowed_symbols, evaluate=True)
    p_lhs_raw, p_rhs_raw = _to_sympy_eq(prev_expr, allowed_symbols, evaluate=False)

    prev_diff = sp.simplify(p_lhs - p_rhs)
    next_diff = sp.simplify(n_lhs - n_rhs)

    # 1. Pure symbolic equivalence check
    if _are_diffs_locus_equivalent(prev_diff, next_diff, p_lhs, p_rhs):
        return True, None

    # 2. Given-Aware Equivalence Check (Fixes FGA-03: allows substituting known prose_givens like R_2=6, R_3=12!)
    if prose_givens:
        locs = {s: sp.Symbol(s, positive=True) for s in allowed_symbols}
        subs_map = {
            locs[k]: sp.Rational(str(v))
            for k, v in prose_givens.items()
            if k in locs
        }
        if subs_map:
            p_lhs_sub = sp.simplify(p_lhs.subs(subs_map))
            p_rhs_sub = sp.simplify(p_rhs.subs(subs_map))
            n_lhs_sub = sp.simplify(n_lhs.subs(subs_map))
            n_rhs_sub = sp.simplify(n_rhs.subs(subs_map))
            if _are_diffs_locus_equivalent(
                sp.simplify(p_lhs_sub - p_rhs_sub),
                sp.simplify(n_lhs_sub - n_rhs_sub),
                p_lhs_sub,
                p_rhs_sub,
            ):
                return True, None

            # Buggy Rule 8: WRONG_GIVEN_SUBSTITUTION (student swapped two given values, e.g., R_1 <-> R_2)
            given_keys = [k for k in prose_givens if k in locs]
            for i in range(len(given_keys)):
                for j in range(i + 1, len(given_keys)):
                    k1, k2 = given_keys[i], given_keys[j]
                    if prose_givens[k1] != prose_givens[k2]:
                        swapped = dict(subs_map)
                        swapped[locs[k1]], swapped[locs[k2]] = subs_map[locs[k2]], subs_map[locs[k1]]
                        sw_diff = sp.simplify(p_lhs.subs(swapped) - p_rhs.subs(swapped))
                        if _are_diffs_locus_equivalent(sw_diff, sp.simplify(n_lhs_sub - n_rhs_sub), p_lhs.subs(swapped), p_rhs.subs(swapped)):
                            return False, "WRONG_GIVEN_SUBSTITUTION"

    # Buggy Rule 1: PARALLEL_SERIES_CONFUSION (adding parallel resistors R_p = R1 + R2)
    if parallel_resistors is not None:
        r1, r2 = sp.Rational(str(parallel_resistors[0])), sp.Rational(str(parallel_resistors[1]))
        if sp.simplify(n_rhs - (r1 + r2)) == 0 or sp.simplify(n_lhs - (r1 + r2)) == 0:
            return False, "PARALLEL_SERIES_CONFUSION"

    # Buggy Rule 2: RECIPROCAL_INVERSION_OMITTED (1/R_p = k => R_p = k)
    if p_lhs.is_Pow and p_lhs.args[1] == -1:
        base_sym = p_lhs.args[0]
        if n_lhs == base_sym and sp.simplify(n_rhs - p_rhs) == 0 and sp.simplify(p_rhs - 1) != 0:
            return False, "RECIPROCAL_INVERSION_OMITTED"

    # Buggy Rule 3: FRACTION_DENOMINATOR_ADD_ERROR (a/b + c/d => (a+c)/(b+d) or 1/(b+d))
    if isinstance(p_rhs_raw, sp.Add) and len(p_rhs_raw.args) == 2:
        dens = [sp.fraction(sp.sympify(arg))[1] for arg in p_rhs_raw.args]
        nums = [sp.fraction(sp.sympify(arg))[0] for arg in p_rhs_raw.args]
        if all(d != 1 for d in dens):
            naive_add_1 = sum(nums) / sum(dens)
            naive_add_2 = sp.Integer(1) / sum(dens)
            if sp.simplify(n_rhs - naive_add_1) == 0 or sp.simplify(n_rhs - naive_add_2) == 0:
                return False, "FRACTION_DENOMINATOR_ADD_ERROR"

    # Buggy Rule 4: SIGN_FLIP_ERROR (ax + b = c => ax = c + b)
    if isinstance(p_lhs_raw, sp.Add):
        for term in p_lhs_raw.args:
            rem = sp.simplify(p_lhs - term)
            if sp.simplify(n_lhs - rem) == 0 and sp.simplify(n_rhs - (p_rhs + term)) == 0 and term != 0:
                return False, "SIGN_FLIP_ERROR"

    # Buggy Rule 5: DISTRIBUTIVE_EXPANSION_INCOMPLETE (k*(x + b) = c => k*x + b = c)
    if isinstance(p_lhs_raw, sp.Mul) and len(p_lhs_raw.args) == 2:
        f0, f1 = p_lhs_raw.args
        coeff, group = (f0, f1) if isinstance(f1, sp.Add) else ((f1, f0) if isinstance(f0, sp.Add) else (None, None))
        if coeff is not None and isinstance(group, sp.Add) and len(group.args) == 2 and coeff != 1:
            t0, t1 = group.args
            buggy_exp_1 = sp.simplify(coeff * t0 + t1)
            buggy_exp_2 = sp.simplify(t0 + coeff * t1)
            if sp.simplify(n_rhs - p_rhs) == 0 and (
                sp.simplify(n_lhs - buggy_exp_1) == 0 or sp.simplify(n_lhs - buggy_exp_2) == 0
            ):
                return False, "DISTRIBUTIVE_EXPANSION_INCOMPLETE"

    # Buggy Rule 6: DIVISION_ONE_TERM_ONLY (a*x + b = c => x + b = c/a)
    if isinstance(p_lhs_raw, sp.Add) and len(p_lhs_raw.args) == 2:
        for idx_t in (0, 1):
            t_mul = p_lhs_raw.args[idx_t]
            t_other = p_lhs_raw.args[1 - idx_t]
            if isinstance(t_mul, sp.Mul):
                num_coeffs = [a for a in t_mul.args if a.is_Number and a != 1 and a != 0]
                if num_coeffs:
                    c_div = num_coeffs[0]
                    buggy_lhs = sp.simplify((t_mul / c_div) + t_other)
                    buggy_rhs = sp.simplify(p_rhs / c_div)
                    if sp.simplify(n_lhs - buggy_lhs) == 0 and sp.simplify(n_rhs - buggy_rhs) == 0 and t_other != 0:
                        return False, "DIVISION_ONE_TERM_ONLY"

    # Buggy Rule 7: PERCENT_BASE_REVERSAL_DI (dividing change by final value instead of initial base value in DI tables)
    if di_base_and_final is not None:
        base_v, final_v = sp.Rational(str(di_base_and_final[0])), sp.Rational(str(di_base_and_final[1]))
        if final_v != 0 and base_v != final_v:
            wrong_pct = sp.simplify(((final_v - base_v) / final_v) * 100)
            if sp.simplify(n_rhs - wrong_pct) == 0 or sp.simplify(n_lhs - wrong_pct) == 0:
                return False, "PERCENT_BASE_REVERSAL_DI"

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
    "DISTRIBUTIVE_EXPANSION_INCOMPLETE": {
        "en": "When expanding brackets, multiply every term inside the parenthesis by the outside factor.",
        "hi": "कोष्ठक खोलते समय बाहर की संख्या से कोष्ठक के अंदर के प्रत्येक पद को गुणा करें।",
        "ta": "அடைப்புக்குறியை விரிவாக்கும்போது உள்ளே உள்ள ஒவ்வொரு உறுப்பையும் வெளி எண்ணால் பெருக்கவும்.",
    },
    "DIVISION_ONE_TERM_ONLY": {
        "en": "When dividing an equation by a number, divide every term on both sides — or isolate the variable term first.",
        "hi": "समीकरण में भाग देते समय दोनों पक्षों के प्रत्येक पद में भाग दें, या पहले चर वाले पद को अलग करें।",
        "ta": "சமன்பாட்டை வகுக்கும்போது இரு பக்கங்களிலும் உள்ள ஒவ்வொரு உறுப்பையும் வகுக்கவும்.",
    },
    "PERCENT_BASE_REVERSAL_DI": {
        "en": "In percentage change problems, divide the difference by the initial base period value, not the final period value.",
        "hi": "प्रतिशत परिवर्तन निकालते समय अंतर को प्रारंभिक आधार वर्ष के मान से भाग दें, अंतिम मान से नहीं।",
        "ta": "சதவீத மாற்றத்தைக் கணக்கிடும்போது வித்தியாசத்தை தொடக்க அடிப்படை மதிப்பால் வகுக்கவும்.",
    },
    "WRONG_GIVEN_SUBSTITUTION": {
        "en": "Check the problem givens carefully: verify which numeric value belongs to each symbol before substituting.",
        "hi": "दिए गए मानों की पुनः जाँच करें: प्रत्येक प्रतीक के स्थान पर उसी का सही संख्यात्मक मान रखें।",
        "ta": "கொடுக்கப்பட்ட மதிப்புகளைச் சரிபார்க்கவும்: ஒவ்வொரு குறியீட்டிற்கும் சரியான எண்ணைப் பிரதியிடவும்.",
    },
    "GENERAL_NON_EQUIVALENT_STEP": {
        "en": "This step changes the value of the equation. Re-check the operation applied to both sides.",
        "hi": "यह चरण समीकरण का मान बदल रहा है। दोनों पक्षों पर की गई संक्रिया फिर जाँचें।",
        "ta": "இந்தப் படி சமன்பாட்டின் மதிப்பை மாற்றுகிறது. இரு பக்கச் செயல்பாட்டைச் சரிபார்க்கவும்.",
    },
}

# Reverse value -> trilingual spoken aliases map for zero-leakage answer scrubbing (Fixes FGA-06!)
_VALUE_TO_WORDS: Dict[Fraction, Set[str]] = {}
for _w, _iv in _UNIT_NUM_WORDS.items():
    _VALUE_TO_WORDS.setdefault(Fraction(_iv, 1), set()).add(_w.strip().lower())
for _fw, _fv in _FRACTIONAL_WORDS.items():
    _VALUE_TO_WORDS.setdefault(Fraction(_fv), set()).add(_fw.strip().lower())


def scrub_answer_leakage(hint_text: str, forbidden_answer_tokens: List[str], locale: LocaleCode) -> str:
    """
    Programmatic Trilingual + Rational-Equivalence Zero-Answer-Leakage Gate (Fixes FGA-06):
      Blocks literal strings, Devanagari/Tamil digits, Hindi/Hinglish/Tamil/English number words ("चार", "நான்கு", "डेढ़"),
      AND algebraically equivalent decimals/fractions ("12/3", "3/2", "4.0") matching any forbidden answer!
    """
    fallback = _HINT_TEMPLATES["GENERAL_NON_EQUIVALENT_STEP"][locale.value]
    normalized_digits = hint_text.translate(_SCRIPT_DIGITS)

    forbidden_rationals: Set[Fraction] = set()
    forbidden_words: Set[str] = set()

    for tok in forbidden_answer_tokens:
        if not tok or not tok.strip():
            continue
        t_clean = tok.strip().translate(_SCRIPT_DIGITS)
        pat = rf"(?<![A-Za-z0-9_.]){re.escape(t_clean)}(?![A-Za-z0-9_])"
        if re.search(pat, normalized_digits, flags=re.IGNORECASE):
            return fallback

        try:
            f_val = Fraction(t_clean).limit_denominator(10_000)
            forbidden_rationals.add(f_val)
            if f_val in _VALUE_TO_WORDS:
                forbidden_words.update(_VALUE_TO_WORDS[f_val])
        except ValueError:
            forbidden_words.add(t_clean.lower())

    # Check if any numeric or fractional literal in the hint (e.g. "12/3", "3/2", "4.0") equals a forbidden rational
    if forbidden_rationals:
        for m_frac in re.finditer(r"-?[0-9]+(?:\.[0-9]+)?(?:\s*/\s*[0-9]+(?:\.[0-9]+)?)?", normalized_digits):
            raw_num = m_frac.group(0).replace(" ", "")
            try:
                if "/" in raw_num:
                    n_s, d_s = raw_num.split("/", 1)
                    cand_f = Fraction(n_s) / Fraction(d_s)
                else:
                    cand_f = Fraction(raw_num)
                if cand_f.limit_denominator(10_000) in forbidden_rationals:
                    return fallback
            except (ValueError, ZeroDivisionError):
                continue

    # Check Hindi, Hinglish, Tamil, and English word aliases (e.g. "चार", "chaar", "நான்கு", "डेढ़")
    lower_hint = normalized_digits.lower()
    for word_alias in forbidden_words:
        if re.search(_wb(re.escape(word_alias)), lower_hint, flags=re.IGNORECASE):
            return fallback

    return hint_text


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
