import json
from pathlib import Path

import pytest

from svaraganit.ast_engine import parse_equation_to_ast as P
from svaraganit.braille import ast_to_nemeth_unicode_preview as nemeth, text_to_bharati_braille_unicode as bharati, to_brf
from svaraganit.curriculum_packs import build_bundled_curriculum_packs, public_pack
from svaraganit.problems import product_problems
from svaraganit.exports import deserialize_pack_gzip, serialize_pack_gzip
from svaraganit.verification import as_values, solve_targets, solved_value, verify_step

PACKS = build_bundled_curriculum_packs()
STATIC = Path(__file__).parents[2] / "svaraganit" / "static"


@pytest.mark.parametrize("p", PACKS, ids=lambda p: p.pack_id)
def test_worked_examples_are_correct_and_complete(p):
    it = p.worked_example
    prev = P(it.initial_expression, it.allowed_symbols)
    for s in it.steps:
        cur = P(s.expression, it.allowed_symbols)
        assert verify_step(prev, cur, as_values(it.prose_givens)).valid, s.expression
        prev = cur
    assert solved_value(prev)


@pytest.mark.parametrize("p", PACKS, ids=lambda p: p.pack_id)
def test_transfer_differs_from_practice(p):
    def answers(expr, syms, givens):
        return set(solve_targets([P(expr, syms)], as_values(givens)).values())

    a, b, w = (answers(x.initial_expression, x.allowed_symbols, x.prose_givens) for x in (p, p.transfer, p.worked_example))
    assert a and b and not a & b and not b & w


def test_offline_copy_is_current():
    assert json.loads((STATIC / "data" / "packs.json").read_text(encoding="utf-8")) == json.loads(json.dumps([public_pack(p) for p in product_problems()]))


def test_locales_have_identical_keys():
    k = [set(json.loads((STATIC / "locales" / f"{x}.json").read_text(encoding="utf-8"))) for x in ("en", "hi", "ta")]
    assert k[0] == k[1] == k[2]


def test_svara_round_trip_and_limits():
    for p in PACKS:
        assert deserialize_pack_gzip(serialize_pack_gzip(p)).initial_expression == p.initial_expression
    import gzip

    for blob in (b"nope", gzip.compress(b" " * 3_000_000)):
        with pytest.raises(ValueError):
            deserialize_pack_gzip(blob)


# Expected cells were produced by the reference tools liblouis (Bharati) and Speech Rule Engine 4 (Nemeth) while this version was built.
def test_braille():
    assert bharati("10") == "⠼⠁⠚"
    assert nemeth(P("2*x + 4 = 18")).startswith("⠼⠆")
    assert "⠹" in nemeth(P("1/2 = x")) and "⠼" in nemeth(P("1/2 = x"))
    lines = to_brf(bharati("कक्षा दस का प्रश्न " * 12)).split("\r\n")
    assert max(map(len, lines)) <= 41 and all(ord(c) < 128 for c in "".join(lines))
