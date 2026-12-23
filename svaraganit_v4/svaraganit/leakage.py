"""Answer-leakage detection by value, not by string: digits, decimals, fractions, arithmetic, and hi/ta/en number words."""

from __future__ import annotations

import re
from fractions import Fraction
from typing import Iterable, List, Set, Tuple

from .lexicon import LEX, clean_text
from .speech import _LEXER, _PHRASES, _match, parse_number

_OPS = {"+", "-", "*", "/", "^", "^2", "^3", "=", "(", ")"}
_EXTRA = {"divided": "/", "x": "*", "×": "*", "÷": "/", "−": "-", "**": "^", "भाग": "/", "और": "+"}


def _segments(text: str) -> List[List[Tuple[str, object]]]:
    """Runs of numbers and operators. Any other word ends a run."""
    text = re.sub(r"(?<=[A-Za-z])-(?=[A-Za-z])", " ", clean_text(text))
    # English "do" is not the Hinglish number two
    text = re.sub(r"\b(?:do (?=not|you|the|it|this|that)|(?<=to )do\b|(?<=you )do\b)", " ; ", text, flags=re.I)
    words = [w.lower() for w in _LEXER.findall(text)]
    runs: List[List[Tuple[str, object]]] = [[]]
    i = 0
    while i < len(words):
        if words[i].endswith("ில்") and words[i][:-3] + "ு" in LEX["numbers"]["words"]:
            top = parse_number(words, i + 1)
            if top:
                runs[-1].append(("n", top[0] / Fraction(LEX["numbers"]["words"][words[i][:-3] + "ு"][1])))
                i = top[1]
                continue
        n = parse_number(words, i)
        if n:
            runs[-1].append(("n", n[0]))
            i = n[1]
            continue
        m = _match(words, i, _PHRASES)
        if m and m[0].startswith("frac:"):
            runs[-1].append(("f", Fraction(m[0][5:])))
            i += m[1]
        elif m and m[0] in _OPS:
            runs[-1].append(("o", m[0]))
            i += m[1]
        elif words[i] in _OPS or words[i] in _EXTRA:
            runs[-1].append(("o", _EXTRA.get(words[i], words[i])))
            i += 1
        else:
            # suffixes glued to digits or words ("4க்கு", "चार-का") already split by the lexer; a word breaks the run
            if runs[-1]:
                runs.append([])
            i += 1
    return [r for r in runs if r]


def mentioned_values(text: str) -> Set[Fraction]:
    """Every rational number the text states or spells out, including results of the arithmetic it writes down."""
    found: Set[Fraction] = set()
    for run in _segments(text):
        vals: List[Tuple[str, object]] = []
        for kind, v in run:  # "three quarters" -> 3/4
            if kind == "f":
                if vals and vals[-1][0] == "n":
                    vals[-1] = ("n", vals[-1][1] * v)  # type: ignore[operator]
                else:
                    vals.append(("n", v))
                found.add(vals[-1][1])  # type: ignore[arg-type]
            else:
                vals.append((kind, v))
        found |= {v for k, v in vals if k == "n"}  # type: ignore[misc]
        # evaluate every contiguous sub-expression number (op number)*
        for s in range(len(vals)):
            if vals[s][0] != "n":
                continue
            stack: List[Fraction] = [vals[s][1]]  # type: ignore[list-item]
            if s and vals[s - 1] == ("o", "-"):
                found.add(-stack[0])
            j = s + 1
            while j < len(vals):
                op = vals[j][1]
                if op in ("^2", "^3"):
                    stack[-1] = stack[-1] ** (2 if op == "^2" else 3)
                    j += 1
                    found.add(sum(stack, Fraction(0)))
                    continue
                if vals[j][0] != "o" or op not in "+-*/^" or j + 1 >= len(vals) or vals[j + 1][0] != "n":
                    break
                b: Fraction = vals[j + 1][1]  # type: ignore[assignment]
                if op == "+":
                    stack.append(b)
                elif op == "-":
                    stack.append(-b)
                elif op == "*":
                    stack[-1] *= b
                elif op == "/":
                    if b == 0:
                        break
                    stack[-1] /= b
                elif b.denominator == 1 and abs(b) <= 10 and stack[-1] != 0:
                    stack[-1] **= int(b)
                else:
                    break
                found |= {sum(stack, Fraction(0)), stack[-1]}
                j += 2
    return found


def _token_values(tokens: Iterable[str]) -> Set[Fraction]:
    out: Set[Fraction] = set()
    for t in tokens:
        if t and str(t).strip():
            vals = mentioned_values(str(t).split("=")[-1])
            try:
                out.add(Fraction(clean_text(str(t)).strip()))
            except (ValueError, ZeroDivisionError):
                out |= vals
    return out


def leaks_answer(text: str, forbidden: Iterable[str]) -> bool:
    bad = _token_values(forbidden)
    if not bad:
        return False
    # sign is ignored ("negative four" against 4) and a percentage also counts as its fraction
    said = {abs(v) for v in mentioned_values(text)}
    if "%" in text or re.search(r"percent|प्रतिशत|சதவீத", text, re.I):
        said |= {v / 100 for v in said}
    return bool(said & {abs(b) for b in bad})
