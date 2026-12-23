"""The gateway against a fake HTTP transport. No test here, or anywhere in this suite, contacts Google."""
import json
import logging

import pytest

from svaraganit import schematics
from svaraganit.compiler import ImportRequest, compile_import
from svaraganit.genai_gateway import LIVE, OFFLINE, GenAIError, GenAIGateway
from svaraganit.models import LocaleCode
from svaraganit.speech import OutOfSymbolTableError

KEY = "test-key-not-real"


def wrap(obj):
    return json.dumps({"candidates": [{"content": {"parts": [{"text": obj if isinstance(obj, str) else json.dumps(obj, ensure_ascii=False)}]}}]}).encode()


@pytest.fixture
def gw(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", KEY)

    def make(*replies, **kw):
        calls, q = [], list(replies)

        def transport(url, headers, body, timeout):
            calls.append((url, headers, json.loads(body), timeout))
            r = q.pop(0) if len(q) > 1 else q[0]
            if isinstance(r, Exception):
                raise r
            return r if isinstance(r, tuple) else (200, wrap(r))

        g = GenAIGateway(transport=transport, sleep=lambda s: None, **kw)
        g.calls = calls
        return g

    return make


def test_no_key_means_no_request(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    g = GenAIGateway(transport=lambda *a: pytest.fail("a request was made"))
    assert not g.live_api_available
    assert g.generate_validated_hint("SIGN_FLIP_ERROR", LocaleCode.EN, ["7"])[1] == OFFLINE
    with pytest.raises(OutOfSymbolTableError):
        g.resolve_spoken_intent("please get rid of the constant", LocaleCode.EN, "x + 4 = 7", ["x"])


def test_key_only_in_header_and_never_logged(gw, caplog):
    g = gw((500, b""))
    with caplog.at_level(logging.DEBUG):
        g.generate_validated_hint("SIGN_FLIP_ERROR", LocaleCode.EN, ["7"])
    url, headers, body, timeout = g.calls[0]
    assert headers["x-goog-api-key"] == KEY and KEY not in url + json.dumps(body) + caplog.text and timeout <= 10


def test_grammar_first_then_model_then_validation(gw):
    g = gw({"action": "SUB_BOTH_SIDES", "operand_expr": "4", "confidence": 0.9})
    assert g.resolve_spoken_intent("subtract four from both sides", LocaleCode.EN, "x + 4 = 7", ["x"]).provenance == "deterministic_grammar" and not g.calls
    i = g.resolve_spoken_intent("please get rid of the constant four", LocaleCode.EN, "x + 4 = 7", ["x"])
    assert (i.action, i.operand_expr, i.provenance) == ("SUB_BOTH_SIDES", "4", "live_genai") and "4" in i.readback_text


@pytest.mark.parametrize("reply", [{"action": "DELETE_ALL"}, {"action": "SUB_BOTH_SIDES", "operand_expr": "z", "confidence": 1}, {"action": "COMMIT_EXPRESSION", "operand_expr": "__import__('os')", "confidence": 1}, {"action": "SUB_BOTH_SIDES", "operand_expr": "4", "confidence": 0.3}, "not json", "[1]", (429, b""), (404, b""), GenAIError("NETWORK")])
def test_bad_replies_never_become_steps(gw, reply):
    with pytest.raises(OutOfSymbolTableError):
        gw(reply).resolve_spoken_intent("please get rid of the constant", LocaleCode.EN, "x + 4 = 7", ["x"])


def test_retries_are_bounded_and_rate_limited(gw):
    g = gw((503, b""), max_retries=2)
    with pytest.raises(GenAIError):
        g._call_json("s", {})
    assert len(g.calls) == 3
    g = gw((400, b""))
    with pytest.raises(GenAIError):
        g._call_json("s", {})
    assert len(g.calls) == 1
    g = gw({"a": 1}, per_minute=2)
    g._call_json("s", {}), g._call_json("s", {})
    with pytest.raises(GenAIError, match="RATE_LIMITED"):
        g._call_json("s", {})


def test_leaky_hint_is_replaced_and_model_never_sees_the_answer(gw):
    for bad in ("The answer is seven, well done.", "Move the term so you get 7.", "यह गलत लिपि में लिखा संकेत है"):
        g = gw({"hint": bad})
        assert g.generate_validated_hint("SIGN_FLIP_ERROR", LocaleCode.EN, ["7"])[1] == OFFLINE
        assert '"7"' not in json.dumps(g.calls[0][2])
    g = gw({"hint": "Look at the sign when the term changes sides."})
    assert g.generate_validated_hint("SIGN_FLIP_ERROR", LocaleCode.EN, ["7"]) == ("Look at the sign when the term changes sides.", LIVE)


def test_workflow_f_compile_with_validation_and_fallback(gw):
    q = "A number added to 5 makes 12"
    r = compile_import(ImportRequest(problem_text=q, use_genai=True), gw({"equation": "n + 5 = 12", "unknown": "n", "givens": {}}))
    assert r.pack.initial_expression == "n + 5 = 12" and r.tier.value == "TIER_2_DISCLOSED_AMBIGUITY" and LIVE in r.provenance and "AI_DRAFTED_EQUATION" in r.issues
    for reply in ({"equation": "n = 7", "unknown": "n", "givens": {}}, {"equation": "rm -rf", "unknown": "n"}, (500, b"")):  # solved for the learner, nonsense, server down
        r = compile_import(ImportRequest(problem_text=q, use_genai=True), gw(reply))
        assert r.pack is None and r.needs_first_line and LIVE not in r.provenance and any(i.startswith("GENAI_") for i in r.issues)
    g = gw({"equation": "n + 5 = 12", "unknown": "n", "givens": {}})
    compile_import(ImportRequest(problem_text=q), g)
    assert not g.calls  # the learner did not ask for AI


def test_ai_cannot_raise_a_diagram_tier(gw):
    prose = "V = 12 V. R_1 = 4 ohm, R_2 = 6 ohm, R_3 = 12 ohm"
    r = compile_import(ImportRequest(problem_text=prose, svg_text=schematics.crossing(), use_genai=True), gw({"nodes": [], "edges": []}))
    assert r.tier.value != "TIER_1_VERIFIED"
