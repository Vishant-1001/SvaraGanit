"""Deterministic trilingual spoken-math normaliser: clean -> tokenise -> numbers -> operators -> symbols -> validated ASTIntent."""

from __future__ import annotations

import re
from fractions import Fraction
from typing import Any, List, Optional, Sequence, Tuple

from .ast_engine import UnsafeExpressionError, parse_equation_to_ast, unparse
from .lexicon import LEX, clean_text, format_number
from .models import ASTIntent


class OutOfSymbolTableError(ValueError):
    """The utterance contains a word or symbol that cannot be resolved safely."""

    def __init__(self, message: str, code: str = "NOT_UNDERSTOOD", detail: str = "") -> None:
        super().__init__(message)
        self.code = code
        self.detail = detail


_WORDS = LEX["numbers"]["words"]


def _phrase_index(table: dict) -> List[Tuple[Tuple[str, ...], str]]:
    rows = [(tuple(p.lower().split()), tok) for tok, ps in table.items() for p in ps]
    return sorted(rows, key=lambda r: -len(r[0]))


_PHRASES = _phrase_index(LEX["phrases"])
_COMMANDS = _phrase_index(LEX["commands"])
_LETTERS = {w.lower(): sym for sym, ws in LEX["letters"].items() for w in ws}
_FILLERS = {w.lower() for w in LEX["fillers"]}
_AUX = {w.lower() for w in LEX["auxiliary"]}
_LEXER = re.compile(r"[0-9]+(?:,[0-9]{2,3})*(?:\.[0-9]+)?|[A-Za-z]+(?:_[A-Za-z0-9]+)+|[A-Za-z]+[0-9]+|[A-Za-z]+|[\u0900-\u0963\u0971-\u097f]+|[\u0b80-\u0be5]+|\*\*|[-+*/^()=×÷−%]")

Tok = Tuple[str, Any]


def tokenize(text: str) -> List[str]:
    text = re.sub(r"(?<=[A-Za-z])-(?=[A-Za-z])", " ", clean_text(text))  # "twenty-five"
    rest = re.sub(r"[\s,;:!?.'\"\u0964\u0965\[\]—–]+", "", _LEXER.sub("", text))
    if rest:
        raise OutOfSymbolTableError(f"Unrecognised character {rest[0]!r}.", "BAD_CHARACTER", rest[0])
    return _LEXER.findall(text)


def _match(words: Sequence[str], i: int, index: List[Tuple[Tuple[str, ...], str]]) -> Optional[Tuple[str, int]]:
    for phrase, tok in index:
        if tuple(words[i : i + len(phrase)]) == phrase:
            return tok, len(phrase)
    return None


def _number_word(w: str) -> Optional[Tuple[str, Fraction]]:
    if w[0].isdigit():
        return "n", Fraction(w.replace(",", ""))
    hit = _WORDS.get(w)
    if hit is None and w.endswith(("ால்", "ை", "ைக்")):  # Tamil case endings: இரண்டால் "by two", நான்கை "four" (object)
        stem = re.sub("(ால்|ைக்|ை)$", "", w)
        hit = _WORDS.get(stem + "ு") or _WORDS.get(stem)
    return (hit[0], Fraction(hit[1])) if hit else None


def parse_number(words: Sequence[str], i: int) -> Optional[Tuple[Fraction, int]]:
    """Greedy spoken-number parser. Adjacent numbers that do not compose are left separate (and rejected later)."""
    start = i
    th: Optional[Fraction] = None
    hu: Optional[Fraction] = None
    lo: Optional[Fraction] = None
    lo_ten = False
    prefix: Optional[Fraction] = None

    def special(k: int) -> Optional[Tuple[str, int]]:
        m = _match(words, k, _PHRASES)
        return m if m and (m[0] in ("sava", "sadhe", "paune", ".") or m[0].startswith("mix:")) else None

    while i < len(words):
        sp = special(i)
        if sp and sp[0] != "." and lo is None and th is None and hu is None:
            if sp[0].startswith("mix:"):
                lo, i = Fraction(sp[0][4:]), i + sp[1]
                continue
            nxt = _number_word(words[i + sp[1]]) if i + sp[1] < len(words) else None
            delta = {"sava": Fraction(1, 4), "sadhe": Fraction(1, 2), "paune": Fraction(-1, 4)}[sp[0]]
            if nxt and nxt[0] in "un":
                lo, i = nxt[1] + delta, i + sp[1] + 1
            elif sp[0] == "sava":
                lo, i = Fraction(5, 4), i + sp[1]
            else:
                break
            prefix = lo
            continue
        nw = _number_word(words[i])
        if nw is None:
            if words[i] == "and" and i > start and words[i - 1] in ("hundred", "thousand") and i + 1 < len(words) and _number_word(words[i + 1]):
                i += 1
                continue
            break
        cls, val = nw
        if cls == "n":
            if i != start:
                break
            lo, lo_ten = val, False
            if "." in words[i]:
                i += 1
                break
        elif cls in "ut":
            if lo is None:
                lo, lo_ten = val, cls == "t"
            elif lo_ten and cls == "u" and 0 < val < 10:
                lo, lo_ten = lo + val, False
            else:
                break
        elif cls == "h":
            if hu is not None or (lo is not None and not 0 < lo < 100):
                break
            hu, lo, lo_ten = (lo if lo is not None else Fraction(1)) * 100, None, False
        elif cls == "th":
            coef = (hu or 0) + (lo or 0)
            if th is not None or coef > 99:
                break
            th, hu, lo, lo_ten = (coef or Fraction(1)) * 1000, None, None, False
        elif cls == "H":
            if hu is not None or lo is not None:
                break
            hu = val
        else:  # fused Tamil thousands
            if th is not None or hu is not None or lo is not None:
                break
            th = val
        i += 1
    if th is None and hu is None and lo is None:
        return None
    total = (th or 0) + (hu or 0) + (lo or 0)
    mixed = {("a", "half"): "1/2", ("one", "half"): "1/2", ("a", "quarter"): "1/4", ("one", "quarter"): "1/4", ("three", "quarters"): "3/4"}
    if words[i : i + 1] == ["and"] and tuple(words[i + 1 : i + 3]) in mixed and total.denominator == 1:  # "one and a half"
        return total + Fraction(mixed[tuple(words[i + 1 : i + 3])]), i + 3
    dot = special(i) if i < len(words) else None
    if dot and dot[0] == "." and total.denominator == 1 and prefix is None:
        j, digits = i + dot[1], ""
        while j < len(words):
            nw = _number_word(words[j])
            if not nw or nw[0] not in "utn" or nw[1].denominator != 1:
                break
            if nw[0] == "t" and j + 1 < len(words) and (_number_word(words[j + 1]) or ("", 0))[0] == "u" and 0 < _number_word(words[j + 1])[1] < 10:  # type: ignore[index]
                digits += str(int(nw[1] + _number_word(words[j + 1])[1]))  # type: ignore[index]
                j += 1
            else:
                digits += words[j] if nw[0] == "n" else str(int(nw[1]))
            j += 1
        if digits:
            total = Fraction(f"{int(total)}.{digits}")
            i = j
    return total, i


def _match_symbol(raw: Sequence[str], i: int, allowed: Sequence[str]) -> Optional[Tuple[str, int]]:
    """Longest allowed symbol starting here, spoken as 'R p', 'R one', 'angle A', 'आर एक', 'R_1' or 'R1'."""

    def letter(w: str) -> str:
        return _LETTERS.get(w.lower(), w)

    best: Optional[Tuple[str, int]] = None
    for sym in allowed:
        base, _, sub = sym.partition("_")
        w = raw[i]
        if w == sym or w.lower() == sym.lower() or (sub and w.lower() == (base + sub).lower()):
            cand = (sym, 1)
            if w == sym:
                return cand
        elif sub and i + 1 < len(raw) and letter(w).lower() == base.lower():
            if sub.isdigit():
                nxt = parse_number([x.lower() for x in raw], i + 1)
                # take a single number word so "R one over six" reads as R_1 / 6
                if nxt and nxt[0] == int(sub):
                    cand = (sym, nxt[1] - i)
                elif (one := _number_word(raw[i + 1].lower())) and one[1] == int(sub):
                    cand = (sym, 2)
                else:
                    continue
            elif letter(raw[i + 1]).lower() == sub.lower():
                cand = (sym, 2)
            else:
                continue
        elif not sub and letter(w) == sym:
            cand = (sym, 1)
        else:
            continue
        if best is None or cand[1] > best[1]:
            best = cand
    return best


def _to_expression(raw: List[str], allowed: Sequence[str]) -> str:
    words = [w.lower() for w in raw]
    out: List[Tok] = []
    i = 0
    while i < len(words):
        m = _match(words, i, _PHRASES)
        sym = _match_symbol(raw, i, allowed)
        if sym and not (m and m[1] > sym[1]):
            out.append(("sym", sym[0]))
            i += sym[1]
            continue
        # Tamil "ஆறில் ஒன்று" = one sixth: locative denominator before the numerator
        if words[i].endswith("ில்") and words[i][:-3] + "ு" in _WORDS:
            top = parse_number(words, i + 1)
            if top:
                den = Fraction(_WORDS[words[i][:-3] + "ு"][1])
                out += [("num", format_number(top[0])), ("op", "/"), ("num", format_number(den))]
                i = top[1]
                continue
        n = parse_number(words, i)
        if n:
            if out and out[-1][0] == "num":
                raise OutOfSymbolTableError("Two numbers were heard without an operation between them.", "ADJACENT_NUMBERS")
            out.append(("num", format_number(n[0], prefer_decimal=True)))
            i = n[1]
            continue
        if m:
            tok, length = m
            if tok.startswith("frac:"):
                p, q = tok[5:].split("/")
                out += [("op", "/"), ("num", q)] if out and out[-1][0] == "num" else [("num", p), ("op", "/"), ("num", q)]
            elif tok == ".":
                raise OutOfSymbolTableError("A decimal point was heard without digits.", "INCOMPLETE")
            elif tok in ("sava", "sadhe", "paune") or tok.startswith("mix:"):
                raise OutOfSymbolTableError(f"Could not understand {raw[i]!r}.", detail=raw[i])
            else:
                out += [("op", tok)]
            i += length
            continue
        if words[i] in _FILLERS:
            i += 1
            continue
        if raw[i] in ("+", "-", "*", "/", "^", "**", "(", ")", "=", "×", "÷", "−"):
            out.append(("op", raw[i]))
            i += 1
            continue
        kind = "UNKNOWN_SYMBOL" if re.fullmatch(r"[A-Za-z]([_A-Za-z0-9]*)?", raw[i]) and len(raw[i]) <= 4 else "NOT_UNDERSTOOD"
        raise OutOfSymbolTableError(f"Unrecognised word {raw[i]!r}; known symbols are {list(allowed)}.", kind, raw[i])
    return " ".join(t[1] for t in out)


def spoken_expression(utterance: str, allowed_symbols: Sequence[str]) -> str:
    """Canonical text of a dictated expression or equation."""
    text = _to_expression(tokenize(utterance), allowed_symbols)
    try:
        return unparse(parse_equation_to_ast(text, list(allowed_symbols)))
    except UnsafeExpressionError as exc:
        raise OutOfSymbolTableError(str(exc), exc.code, exc.detail) from exc


def readback(action: str, operand: Optional[str], lang: str) -> str:
    rb = LEX["readback"][lang]
    return rb[action].replace("{op}", (operand or rb["all"]).replace("_", " "))


def normalize_vernacular_math_utterance(utterance: str, allowed_symbols: List[str], lang: str = "en") -> ASTIntent:
    """Convert Hindi/Hinglish, Tamil/Tanglish or English speech into a symbol-validated ASTIntent."""
    if not utterance or not utterance.strip():
        raise OutOfSymbolTableError("Nothing was heard.", "INCOMPLETE")
    if len(utterance) > 400:
        raise OutOfSymbolTableError("The utterance is too long.", "TOO_LARGE")
    raw = tokenize(utterance)
    words = [w.lower() for w in raw]
    if not words:
        raise OutOfSymbolTableError("Nothing was heard.", "INCOMPLETE")
    hits: List[Tuple[str, int, int]] = []
    i = 0
    while i < len(words):
        m = _match(words, i, _COMMANDS)
        if m:
            hits.append((m[0], i, m[1]))
            i += m[1]
        else:
            i += 1
    names = [h[0] for h in hits]
    has_eq = any(w == "=" or (_match(words, k, _PHRASES) or ("",))[0] == "=" for k, w in enumerate(words) if w != "is")

    if "INVERT_BOTH_SIDES" in names and not has_eq:
        return ASTIntent(action="INVERT_BOTH_SIDES", readback_text=readback("INVERT_BOTH_SIDES", None, lang))
    if "SUBSTITUTE_GIVEN" in names and not has_eq:
        start, length = next((h[1], h[2]) for h in hits if h[0] == "SUBSTITUTE_GIVEN")
        rest = raw[:start] + raw[start + length :]
        target = next((s[0] for k in range(len(rest)) if (s := _match_symbol(rest, k, allowed_symbols))), None)
        return ASTIntent(action="SUBSTITUTE_GIVEN", target_symbol=target, readback_text=readback("SUBSTITUTE_GIVEN", target, lang))
    if "both" in names and not has_eq:
        verbs = [h for h in hits if h[0].endswith("_BOTH_SIDES")]
        if not verbs:
            raise OutOfSymbolTableError("Say whether to add, subtract, multiply or divide.", "NEEDS_OPERATION")
        # English puts the verb first ("subtract minus 3 ..."); Hindi and Tamil put it last
        verb = verbs[0] if re.match(r"[a-z]", words[verbs[0][1]]) and verbs[0][1] <= 1 else verbs[-1]
        drop = set(range(verb[1], verb[1] + verb[2]))
        for h in hits:
            if h[0] == "both":
                drop |= set(range(h[1], h[1] + h[2]))
        after = verb[1] + verb[2]
        if after < len(words) and words[after] in _AUX:  # "घटा दो" = "please subtract", not "two"
            drop.add(after)
        operand_words = [w for k, w in enumerate(raw) if k not in drop and w.lower() not in ("by", "ஆல்", "से")]
        if not any(w.lower() not in _FILLERS for w in operand_words):
            raise OutOfSymbolTableError("Say which number or term to use on both sides.", "NEEDS_OPERAND")
        operand = spoken_expression(" ".join(operand_words), allowed_symbols)
        return ASTIntent(action=verb[0], operand_expr=operand, readback_text=readback(verb[0], operand, lang))  # type: ignore[arg-type]
    expr = spoken_expression(utterance, allowed_symbols)
    return ASTIntent(action="COMMIT_EXPRESSION", operand_expr=expr, readback_text=readback("COMMIT_EXPRESSION", expr, lang))
