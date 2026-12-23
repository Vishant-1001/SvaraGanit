import pytest

from svaraganit.leakage import leaks_answer, mentioned_values
from svaraganit.lexicon import LEX
from svaraganit.models import LocaleCode
from svaraganit.pedagogy import scrub_answer_leakage


@pytest.mark.parametrize("hint", ["It is 4", "try 4.0", "that is 12/3", "8/2 maybe", "8 divided by 2", "the answer is four", "6 minus 2 gives it", "उत्तर चार ओम है!", "उत्तर ४ है", "बारह बटा तीन", "chaar aayega", "உங்கள் விடை நான்கு!", "விடை ௪", "-4 without the sign", "400%"])
def test_leaks_are_caught(hint):
    assert leaks_answer(hint, ["4"])
    for loc in LocaleCode:
        assert not leaks_answer(scrub_answer_leakage(hint, ["4"], loc), ["4"])


@pytest.mark.parametrize("hint", ["Do the same to both sides", "Check the 40 in your line", "हर भिन्न का हर समान करें", "இரு பக்கமும் கழிக்கவும்", "It is 5"])
def test_safe_hints_pass(hint):
    assert not leaks_answer(hint, ["4"])


def test_no_template_mentions_a_number():
    assert [(c, h) for c, d in LEX["hints"].items() for rows in d.values() for h in rows if mentioned_values(h)] == []


def test_mixed_numbers():
    assert leaks_answer("It is one and a half", ["1.5"]) and leaks_answer("two and three quarters", ["11/4"])
