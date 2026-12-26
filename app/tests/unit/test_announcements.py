"""A step announcement must fit the 16-syllable budget without hiding or misstating the change."""
import re

import pytest

from svaraganit.ast_engine import compute_concise_step_diff as diff
from svaraganit.ast_engine import parse_equation_to_ast as P
from svaraganit.curriculum_packs import build_bundled_curriculum_packs
from svaraganit.lexicon import estimate_syllables
from svaraganit.models import LocaleCode

COUNTS = dict(zero=2, one=1, two=1, three=1, four=1, five=1, six=1, seven=2, eight=1, nine=1, ten=1, eleven=3, twelve=1, thirteen=2, fourteen=2, fifteen=2, sixteen=2, seventeen=3, eighteen=2, nineteen=2,
              twenty=2, thirty=2, forty=2, fifty=2, sixty=2, seventy=3, eighty=2, ninety=2, hundred=2, thousand=2, equals=2, plus=1, minus=2, times=1, over=2, start=1, end=1, fraction=2, denominator=5, numerator=4,
              squared=1, to=1, the=1, power=2, negative=3, open=2, close=1, bracket=2, now=1, left=1, right=1, side=1, sides=1, both=1, term=1, base=1, exponent=3, angle=2, step=1, recorded=3, chunk=1, expression=3, group=1)
COUNTS["is"] = 1


def steps():
    for p in build_bundled_curriculum_packs():
        w = p.worked_example
        lines = [w.initial_expression, *(s.expression for s in w.steps)]
        yield from ((p, w.allowed_symbols, a, b) for a, b in zip(lines, lines[1:]))


def test_english_estimate_matches_hand_counts():
    assert {w: estimate_syllables(w, "en") for w in COUNTS} == COUNTS


def test_worked_steps_are_short_and_always_say_the_maths():
    for p, sym, a, b in steps():
        text, n = diff(P(a, sym), P(b, sym), p.locale)
        assert n <= (16 if p.locale.value != 'ta' else 20), (p.pack_id, text, n)  # Tamil needs more syllables for the same maths
        assert "[" not in text, (p.pack_id, text)


@pytest.mark.parametrize("a,b,want", [
    ("P = ((B_25 - B_24)/B_24)*100", "P = ((65 - 50)/50)*100", "B 25 is 65, B 24 is 50"),
    ("3*x + 6 + y + z = 21 + y + z", "3*x + 6 + y + z - 6 = 21 + y + z - 6", "Both sides minus 6"),
])
def test_wording(a, b, want):
    s = ["P", "B_25", "B_24", "x", "y", "z"]
    assert diff(P(a, s), P(b, s), LocaleCode.EN, max_syllables=8)[0] == want


def test_unclear_changes_never_use_the_short_wording():
    s = ["P", "B_25", "B_24", "R"]

    def said(a, b):
        return diff(P(a, s), P(b, s), LocaleCode.EN, max_syllables=1)[0]

    old = "P = ((B_25 - B_24)/B_24)*100"
    assert " is " not in said(old, "P = ((65 - 50)/40)*100")  # one symbol given two values
    assert " is " not in said(old, "P = ((65 - 50)/B_24)*100")  # replaced in one place only
    assert "Both" not in said("P + 6 = 21", "P + 6 - 6 = 21 + 6")
    assert not re.match(r"1 over 4 now", said("1/R = 1/4 + 1/4", "1/R = 3/12 + 1/4"))  # which quarter?
