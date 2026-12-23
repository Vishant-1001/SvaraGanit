"""Each rule: a mistake it must name, and near misses it must not name."""
import pytest

from svaraganit.ast_engine import UnsafeExpressionError, parse_equation_to_ast as P
from svaraganit.verification import as_values, verify_step

G = {"R_1": 6.0, "R_2": 12.0, "B_24": 120.0, "B_25": 150.0}


def check(a, b, givens=None, rel=()):
    v = verify_step(P(a), P(b), as_values(givens), [P(r) for r in rel])
    return v.valid, v.code


@pytest.mark.parametrize("a,b,g,code", [
    ("1/R_p = 1/4", "R_p = 1/4", None, "RECIPROCAL_INVERSION_OMITTED"),
    ("1/R_p = 1/6 + 1/12", "R_p = 18", None, "PARALLEL_SERIES_CONFUSION"),
    ("1/R_p = 1/6 + 1/12", "1/R_p = 2/18", None, "FRACTION_DENOMINATOR_ADD_ERROR"),
    ("2*x + 4 = 18", "2*x = 22", None, "SIGN_FLIP_ERROR"),
    ("3*(x + 2) = 21", "3*x + 2 = 21", None, "DISTRIBUTIVE_EXPANSION_INCOMPLETE"),
    ("2*x + 4 = 18", "x + 4 = 9", None, "DIVISION_ONE_TERM_ONLY"),
    ("1/R_p = 1/R_1 + 1/R_2", "1/R_p = 1/12 + 1/12", G, "WRONG_GIVEN_SUBSTITUTION"),
    ("P = ((B_25 - B_24)/B_24)*100", "P = 20", G, "PERCENT_BASE_REVERSAL_DI"),
    ("x/(x - 1) = 1/(x - 1)", "x = 1", None, "DOMAIN_RESTRICTION_VIOLATED"),
    ("2*x + 4 = 18", "2*x = 15", None, "GENERAL_NON_EQUIVALENT_STEP"),
])
def test_named_mistakes(a, b, g, code):
    assert check(a, b, g) == (False, code)


@pytest.mark.parametrize("a,b,g,rel", [
    ("1/R_p = 1/4", "R_p = 4", None, ()), ("1/R_p = 1/6 + 1/12", "1/R_p = 3/12", None, ()), ("2*x + 4 = 18", "2*x = 14", None, ()), ("3*(x + 2) = 21", "x + 2 = 7", None, ()), ("3*(x + 2) = 21", "3*x + 6 = 21", None, ()),
    ("2*x + 4 = 18", "x + 2 = 9", None, ()), ("1/R_p = 1/R_1 + 1/R_2", "1/R_p = 1/6 + 1/12", G, ()), ("P = ((B_25 - B_24)/B_24)*100", "P = 25", G, ()), ("6/x + 1 = 4", "6 = 3*x", None, ()),
    ("1/R_p = 1/6 + 1/12", "R_p = 4", None, ()), ("R_p = 4", "R_e = 3 + R_p", None, ("R_e = 3 + R_p",)), ("x = 7", "7 = x", None, ()),
])
def test_correct_steps_are_not_flagged(a, b, g, rel):
    assert check(a, b, g, rel) == (True, None)


def test_lost_root_and_identities_are_rejected():
    assert not check("x^2 = 2*x", "x = 2")[0]
    assert not check("x = 1", "0 = 0")[0]
    assert not check("x = 1", "1 = 2")[0]


@pytest.mark.parametrize("text", ["__import__('os').system('x')", "x.__class__", "lambda: 1", "x; y", "[i for i in x]", "exec(x)", "x" * 300, "9" * 13, "x^999", "((((((((((((((((((((((((((x))))))))))))))))))))))))))"])
def test_hostile_input_is_refused(text):
    with pytest.raises(UnsafeExpressionError):
        P(text, ["x", "y"])
