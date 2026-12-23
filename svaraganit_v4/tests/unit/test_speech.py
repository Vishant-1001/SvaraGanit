import pytest

from svaraganit.lexicon import estimate_syllables, number_to_words
from svaraganit.speech import OutOfSymbolTableError, normalize_vernacular_math_utterance, parse_number

S = ["x", "R_p", "R_1", "angle_A"]


@pytest.mark.parametrize("lang", ["hi", "ta", "en"])
def test_every_number_0_to_9999_round_trips(lang):
    for n in range(10000):
        words = number_to_words(n, lang).lower().split()
        assert parse_number(words, 0) == (n, len(words)), (n, words)


@pytest.mark.parametrize("said,action,operand", [
    ("एक बटा R_p बराबर एक बटा छह जमा एक बटा बारह", "COMMIT_EXPRESSION", "1/R_p = 1/6 + 1/12"),
    ("दोनों पक्षों से चार घटा दो", "SUB_BOTH_SIDES", "4"),  # the last word is an auxiliary verb, not 2
    ("इரு பக்கமும் நான்கு கழி".replace("इ", "இ"), "SUB_BOTH_SIDES", "4"),
    ("இரு பக்கத்தையும் இரண்டால் வகுக்கவும்", "DIV_BOTH_SIDES", "2"),
    ("divide both sides by two", "DIV_BOTH_SIDES", "2"),
    ("dono side ko ulta karo", "INVERT_BOTH_SIDES", None),
    ("x बराबर साढ़े तीन", "COMMIT_EXPRESSION", "x = 3.5"),
    ("x சமம் ஆறில் ஒன்று", "COMMIT_EXPRESSION", "x = 1/6"),
    ("x equals twenty five point zero five", "COMMIT_EXPRESSION", "x = 25.05"),
    ("x equals minus seven", "COMMIT_EXPRESSION", "x = -7"),
])
def test_commands(said, action, operand):
    i = normalize_vernacular_math_utterance(said, S)
    assert (i.action, i.operand_expr) == (action, operand)


@pytest.mark.parametrize("said,code", [("banana equals two", "NOT_UNDERSTOOD"), ("z equals two", "UNKNOWN_SYMBOL"), ("x equals two three", "ADJACENT_NUMBERS"), ("", "INCOMPLETE"), ("both sides", "NEEDS_OPERATION"), ("x" * 500, "TOO_LARGE")])
def test_abstains_instead_of_guessing(said, code):
    with pytest.raises(OutOfSymbolTableError) as e:
        normalize_vernacular_math_utterance(said, S)
    assert e.value.code == code


def test_syllables():
    assert estimate_syllables("सात", "hi") == 1
    assert estimate_syllables("twelve", "en") == 1
    assert estimate_syllables("நான்கு", "ta") == 2
