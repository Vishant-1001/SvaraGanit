"""Shared trilingual lexicon access, number <-> words, and syllable estimation (mirrored by static/js/kernel.js)."""

from __future__ import annotations

import json
import re
import unicodedata
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "static" / "data"
LEX: dict = json.loads((DATA_DIR / "lexicon.json").read_text(encoding="utf-8"))
BRAILLE: dict = json.loads((DATA_DIR.parents[1] / "lab_data" / "braille.json").read_text(encoding="utf-8"))
VOCAB: dict = LEX["vocab"]
SCRIPT_DIGITS = str.maketrans("०१२३४५६७८९௦௧௨௩௪௫௬௭௮௯", "01234567890123456789")


def clean_text(text: str) -> str:
    """NFC (which keeps Devanagari nukta decomposed), script digits -> ASCII, joiners removed."""
    text = unicodedata.normalize("NFC", text).translate(SCRIPT_DIGITS)
    return re.sub("[\u200b-\u200d\ufeff]", "", text)


@lru_cache(maxsize=None)
def number_to_words(n: int, lang: str) -> str:
    """Spoken form of 0..9999 in hi / ta / en."""
    if not 0 <= n <= 9999:
        raise ValueError("number_to_words supports 0..9999")
    c = LEX["numbers"]["canonical"][lang]
    if n == 0:
        return c["u"][0]
    parts: list[str] = []
    th, rest = divmod(n, 1000)
    hu, r = divmod(rest, 100)
    if lang == "ta":
        if th:
            parts.append(c["th"][str(th * 1000)][1 if rest else 0])
        if hu:
            parts.append(c["h"][str(hu * 100)][1 if r else 0])
        if r >= 20:
            parts.append(c["t"][str(r - r % 10)][1 if r % 10 else 0])
            r %= 10
        if r:
            parts.append(c["u"][r])
        return " ".join(parts)
    if th:
        parts += [c["u"][th], c["th"]]
    if hu:
        parts += [c["u"][hu], c["h"]]
    if lang == "en" and r >= 20:
        parts.append(c["t"][str(r - r % 10)])
        r %= 10
    if r:
        parts.append(c["u"][r])
    return " ".join(parts)


def _word_syllables(w: str) -> int:
    n = 0
    if "\u0900" <= w[0] <= "\u097f" or "\u0b80" <= w[0] <= "\u0bff":
        deva = w[0] <= "\u097f"
        cons_open = False
        for ch in w:
            cat = unicodedata.category(ch)
            if ch in "\u094d\u0bcd":
                n -= 1
                cons_open = False
            elif cat == "Lo":
                n += 1
                cons_open = "\u0915" <= ch <= "\u0939" or "\u0b95" <= ch <= "\u0bb9"
            elif ch != "\u093c":
                cons_open = False
        if deva and cons_open and n > 1:
            n -= 1  # Hindi word-final schwa is silent
        return max(1, n)
    if (len(w) <= 2 or w.upper() == w) and w not in ("is", "to", "of", "in", "by"):
        return len(w)  # letters are read one by one
    w = re.sub(r"nine(?=t)", "nin", w.lower())
    silent = re.search(r"[^aeiouyl]e$|[^aeiouylcsxz]es$|[^aeiouytdr]ed$|[aeiouy]red$", w)
    return max(1, len(re.findall(r"[aeiouy]+", w)) - (1 if silent else 0))


def estimate_syllables(text: str, lang: str = "") -> int:
    """Vowel-nucleus syllable count. Digits are counted as the number words a voice would speak."""
    text = clean_text(text)
    if not lang:
        lang = "ta" if re.search("[\u0b80-\u0bff]", text) else "hi" if re.search("[\u0900-\u097f]", text) else "en"
    total = 0
    for tok in re.findall(r"[0-9]+|[A-Za-z]+|[\u0900-\u097f]+|[\u0b80-\u0bff]+", text):
        if tok.isascii() and tok.isdigit():
            words = number_to_words(int(tok), lang) if int(tok) <= 9999 else " ".join(number_to_words(int(d), lang) for d in tok)
            total += sum(_word_syllables(w) for w in words.split())
        else:
            total += _word_syllables(tok)
    return total


def format_number(value: Fraction, prefer_decimal: bool = False) -> str:
    """Exact text for a rational: integer, terminating decimal when asked, else p/q."""
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    if prefer_decimal:
        d = value.denominator
        while d % 2 == 0:
            d //= 2
        while d % 5 == 0:
            d //= 5
        if d == 1:
            sign = "-" if value < 0 else ""
            a, k = abs(value), 0
            while a.denominator != 1:
                a *= 10
                k += 1
            s = str(a.numerator).rjust(k + 1, "0")
            return f"{sign}{s[:-k]}.{s[-k:]}"
    return f"{value.numerator}/{value.denominator}"
