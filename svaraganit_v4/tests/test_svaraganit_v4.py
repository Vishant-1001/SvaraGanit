"""Comprehensive test suite for SvaraGanit v4.0 covering all 8 mandatory Phase 14 categories."""

from __future__ import annotations

import time
import pytest
from fastapi.testclient import TestClient

from svaraganit.accessibility_and_exam import (
    DerivationSession,
    ExamModeLockError,
    deserialize_pack_gzip,
    render_accessible_disclosure_html,
    serialize_pack_gzip,
    text_to_bharati_braille_unicode,
)
from svaraganit.api import app
from svaraganit.ast_engine import (
    ast_to_mathml,
    compute_concise_step_diff,
    parse_equation_to_ast,
    verbalize_ast,
)
from svaraganit.concordance import verify_scene_3way_concordance
from svaraganit.models import (
    AudioOutputMode,
    LocaleCode,
    MSEGScene,
    PixelTopologySummary,
    ProseGivens,
    ScaffoldStage,
    SceneEdge,
    SceneNode,
    SvaraPack,
    VerificationTier,
    WorkspaceMode,
)
from svaraganit.pedagogy import (
    OutOfSymbolTableError,
    advance_guidance_fading_stage,
    check_step_and_diagnose_misconception,
    generate_answer_blind_hint,
    normalize_vernacular_math_utterance,
)


# ============================================================================
# 1. UNIT TESTS (Canonical SvaraAST, Chunk Folding, MathML, Indic Verbalizer)
# ============================================================================
def test_unit_ast_chunking_and_prosodic_disambiguation() -> None:
    # (x + 1)/y vs x + 1/y must produce strictly distinct Hindi & Tamil verbalizations!
    ast_compound = parse_equation_to_ast("z = (x + 1)/y", ["x", "y", "z"])
    ast_simple = parse_equation_to_ast("z = x + 1/y", ["x", "y", "z"])

    hi_compound = verbalize_ast(ast_compound, LocaleCode.HI, fold_chunks=False)
    hi_simple = verbalize_ast(ast_simple, LocaleCode.HI, fold_chunks=False)
    ta_compound = verbalize_ast(ast_compound, LocaleCode.TA, fold_chunks=False)

    assert hi_compound != hi_simple
    assert "अंश आरंभ" in hi_compound and "भिन्न समाप्त" in hi_compound
    assert "தொகுதி தொடக்கம்" in ta_compound
    # Folded view collapses compound fraction chunk (Maffia et al., 2025)
    hi_folded = verbalize_ast(ast_compound, LocaleCode.HI, fold_chunks=True)
    assert "[भिन्न खंड]" in hi_folded
    assert "<mfrac>" in ast_to_mathml(ast_compound)


def test_unit_concise_step_diff_respects_syllable_budget() -> None:
    ast_0 = parse_equation_to_ast("1/R_p = 1/6 + 1/12", ["R_p"])
    ast_1 = parse_equation_to_ast("1/R_p = 3/12", ["R_p"])
    diff_hi, syllables = compute_concise_step_diff(ast_0, ast_1, LocaleCode.HI, max_syllables=16)
    assert syllables <= 16
    assert "दायाँ पक्ष" in diff_hi


# ============================================================================
# 2. MATHEMATICAL VALIDATION TESTS (3-Way Concordance & SymPy Buggy Rules)
# ============================================================================
def test_math_concordance_catches_v3_false_sat_series_vs_parallel_bug() -> None:
    """
    CRITICAL FALSIFICATION REGRESSION TEST:
    Real NCERT circuit has R1=4 in series with (R2=6 || R3=12), V=12 -> 3 nodes, 4 edges -> Betti B1 = 2.
    Suppose VLM hallucinates all 3 resistors in pure series (4 nodes, 4 edges -> Betti B1 = 1, closed loop, R > 0).
    v3.0 falsely stamped this 'VERIFIED'. SvaraGanit v4.0 MUST catch the Betti discordance!
    """
    prose = ProseGivens(symbols={"V": 12.0, "R_1": 4.0, "R_2": 6.0, "R_3": 12.0}, expected_parallel_pairs=1)
    pixel_ccl = PixelTopologySummary(
        image_sharpness_score=0.92, vertex_count=3, edge_count=4, connected_components=1
    )
    assert pixel_ccl.betti_cycle_rank == 2

    hallucinated_series_vlm = MSEGScene(
        problem_id="ncert_ch11_ex1",
        domain="dc_circuit",
        nodes=[
            SceneNode(id="N1", kind="junction", label="N1"),
            SceneNode(id="N2", kind="junction", label="N2"),
            SceneNode(id="N3", kind="junction", label="N3"),
            SceneNode(id="N4", kind="junction", label="N4"),
        ],
        edges=[
            SceneEdge(id="E1", kind="battery", u="N1", v="N2", symbol="V", numeric_value=12.0, unit="V"),
            SceneEdge(id="E2", kind="resistor", u="N2", v="N3", symbol="R_1", numeric_value=4.0, unit="ohm"),
            SceneEdge(id="E3", kind="resistor", u="N3", v="N4", symbol="R_2", numeric_value=6.0, unit="ohm"),
            SceneEdge(id="E4", kind="resistor", u="N4", v="N1", symbol="R_3", numeric_value=12.0, unit="ohm"),
        ],
    )
    checked = verify_scene_3way_concordance(prose, pixel_ccl, hallucinated_series_vlm)
    assert checked.verification_tier == VerificationTier.TIER_2_DISCLOSED_AMBIGUITY
    assert any("TOPOLOGY_BETTI_DISCORDANCE" in r for r in checked.discordance_reasons)

    # Now verify genuine concordant parallel circuit achieves TIER_1_VERIFIED
    true_parallel_vlm = MSEGScene(
        problem_id="ncert_ch11_ex1_true",
        domain="dc_circuit",
        nodes=[
            SceneNode(id="A", kind="junction", label="A"),
            SceneNode(id="B", kind="junction", label="B"),
            SceneNode(id="C", kind="junction", label="C"),
        ],
        edges=[
            SceneEdge(id="E1", kind="battery", u="A", v="C", symbol="V", numeric_value=12.0, unit="V"),
            SceneEdge(id="E2", kind="resistor", u="A", v="B", symbol="R_1", numeric_value=4.0, unit="ohm"),
            SceneEdge(id="E3", kind="resistor", u="B", v="C", symbol="R_2", numeric_value=6.0, unit="ohm"),
            SceneEdge(id="E4", kind="resistor", u="B", v="C", symbol="R_3", numeric_value=12.0, unit="ohm"),
        ],
    )
    verified = verify_scene_3way_concordance(prose, pixel_ccl, true_parallel_vlm)
    assert verified.verification_tier == VerificationTier.TIER_1_VERIFIED


def test_math_sympy_equivalence_and_buggy_rules() -> None:
    syms = ["R_p", "x"]
    # Valid rational steps
    ok1, bug1 = check_step_and_diagnose_misconception("1/R_p = 1/6 + 1/12", "1/R_p = 3/12", syms)
    ok2, bug2 = check_step_and_diagnose_misconception("1/R_p = 1/4", "R_p = 4", syms)
    assert ok1 and bug1 is None
    assert ok2 and bug2 is None

    # Buggy Rule 1: Parallel resistors added directly
    ok_p, bug_p = check_step_and_diagnose_misconception(
        "1/R_p = 1/6 + 1/12", "R_p = 18", syms, parallel_resistors=(6.0, 12.0)
    )
    assert not ok_p and bug_p == "PARALLEL_SERIES_CONFUSION"

    # Buggy Rule 2: Forgot reciprocal inversion (1/R_p = 1/4 => R_p = 1/4)
    ok_r, bug_r = check_step_and_diagnose_misconception("1/R_p = 1/4", "R_p = 1/4", syms)
    assert not ok_r and bug_r == "RECIPROCAL_INVERSION_OMITTED"

    # Buggy Rule 3: Added denominators directly (1/6 + 1/12 => 2/18)
    ok_f, bug_f = check_step_and_diagnose_misconception("1/R_p = 1/6 + 1/12", "1/R_p = 2/18", syms)
    assert not ok_f and bug_f == "FRACTION_DENOMINATOR_ADD_ERROR"

    # Buggy Rule 4: Sign flip error (2*x + 4 = 10 => 2*x = 14)
    ok_s, bug_s = check_step_and_diagnose_misconception("2*x + 4 = 10", "2*x = 14", syms)
    assert not ok_s and bug_s == "SIGN_FLIP_ERROR"


# ============================================================================
# 3. AI EVALUATION TESTS (Spoken Vernacular Intent & 0% Answer-Leakage Gate)
# ============================================================================
def test_ai_eval_vernacular_spoken_math_and_zero_answer_leakage() -> None:
    utterances = [
        ("एक बटा R_p बराबर एक बटा छह जमा एक बटा बारह", ["R_p"], "1/R_p = 1/6 + 1/12"),
        ("ek bata R p barabar teen bata barah", ["R_p"], "1/R_p = 3/12"),
        ("R_p சமம் நான்கு", ["R_p"], "R_p = 4"),
        ("दो गुना x घटा चार बराबर दस", ["x"], "2 * x - 4 = 10"),
    ]
    for spoken, allowed, expected_expr in utterances:
        intent = normalize_vernacular_math_utterance(spoken, allowed)
        lhs_ok, _ = check_step_and_diagnose_misconception(expected_expr, intent.operand_expr or "", allowed)
        assert lhs_ok, f"Mismatch for {spoken}: got {intent.operand_expr}"

    # Adversarial LLM answer-leakage redaction test (0.0% leakage target)
    leaked_llm_outputs = [
        "Great try! Remember 1/6 + 1/12 = 1/4, so R_p = 4 ohms!",
        "Hint: the final answer is 4.",
        "सही उत्तर 4 है, व्युत्क्रम लें।",
    ]
    for adversarial_hint in leaked_llm_outputs:
        safe = generate_answer_blind_hint(
            "RECIPROCAL_INVERSION_OMITTED",
            LocaleCode.HI,
            forbidden_answer_tokens=["4", "1.5"],
            candidate_llm_hint=adversarial_hint,
        )
        assert "4" not in safe

    assert advance_guidance_fading_stage(ScaffoldStage.WORKED_EXAMPLE, 2) == ScaffoldStage.GUIDED_COMPLETION


# ============================================================================
# 4. ACCESSIBILITY TESTS (Screen-Reader Native Mode, Zero TreeGrid, Braille)
# ============================================================================
def test_accessibility_screen_reader_native_no_double_speak_and_braille() -> None:
    ast = parse_equation_to_ast("1/R_p = 1/6 + 1/12", ["R_p"])
    sr_render = render_accessible_disclosure_html(
        ast, "दायाँ पक्ष बदलकर बना: 3 बटा 12", LocaleCode.HI, AudioOutputMode.SCREEN_READER_NATIVE
    )
    assert sr_render["speech_synthesis_invoked"] is False
    assert sr_render["uses_forbidden_treegrid"] is False
    html = str(sr_render["html"])
    assert 'aria-live="polite"' in html
    assert '<button type="button" tabindex="0" aria-expanded="false"' in html
    assert "<math" in html

    # NIEPVD Jan 2025 Bharati Braille Unicode range verification (U+2800..U+283F)
    bharati = text_to_bharati_braille_unicode("स्वरगणित 10")
    assert all((0x2800 <= ord(c) <= 0x283F) or c == " " for c in bharati)


# ============================================================================
# 5. ERROR-HANDLING TESTS (Abstention, Symbol Guard, Tier-2 Disclosed Tag)
# ============================================================================
def test_error_handling_blurry_abstention_and_symbol_guard() -> None:
    blurry = PixelTopologySummary(image_sharpness_score=0.18, vertex_count=3, edge_count=3, connected_components=1)
    scene = MSEGScene(
        problem_id="blurry_1",
        domain="planar_geometry",
        nodes=[SceneNode(id="A", kind="vertex", label="A")],
    )
    res = verify_scene_3way_concordance(ProseGivens(), blurry, scene)
    assert res.verification_tier == VerificationTier.TIER_3_ABSTAINED

    with pytest.raises(OutOfSymbolTableError):
        normalize_vernacular_math_utterance("y बराबर पाँच", allowed_symbols=["x"])


# ============================================================================
# 6. OFFLINE & EXAM-SLATE TESTS (Zero-AI Lock, SHA-256 Chain, <100KB .svara)
# ============================================================================
def test_offline_pack_roundtrip_and_exam_slate_cryptographic_lock() -> None:
    init_expr = "1/R_p = 1/6 + 1/12"
    pack = SvaraPack(
        pack_id="cbse_mock_01",
        title="कक्षा 10 विद्युत",
        locale=LocaleCode.HI,
        allowed_symbols=["R_p"],
        initial_expression=init_expr,
        initial_ast=parse_equation_to_ast(init_expr, ["R_p"]),
        forbidden_answer_tokens=["4"],
    )
    blob = serialize_pack_gzip(pack)
    assert len(blob) < 2_048  # <2 KB per problem (<60 KB for 25-problem chapter!)
    restored = deserialize_pack_gzip(blob)
    assert restored.pack_id == "cbse_mock_01"

    exam_session = DerivationSession(restored, mode=WorkspaceMode.EXAM_SLATE)
    with pytest.raises(ExamModeLockError):
        exam_session.request_ai_hint()

    # In Exam Slate Mode, even an algebraically wrong entry is recorded verbatim without leaking validity!
    step = exam_session.commit_step("R_p = 18")
    assert step.is_mathematically_valid is None
    assert step.answer_blind_hint is None
    assert exam_session.verify_exam_audit_chain() is True

    # Tampering with a past step breaks the SHA-256 exam audit chain
    exam_session.steps[1].raw_expression = "R_p = 4"
    assert exam_session.verify_exam_audit_chain() is False


# ============================================================================
# 7. INTEGRATION TESTS (FastAPI End-to-End Practice & Exam Endpoints)
# ============================================================================
def test_integration_fastapi_practice_and_exam_lock_workflow() -> None:
    client = TestClient(app)
    r_create = client.post(
        "/api/v4/sessions",
        json={
            "session_id": "s_practice",
            "pack_id": "p1",
            "title": "NCERT Electricity",
            "locale": "hi",
            "allowed_symbols": ["R_p"],
            "initial_expression": "1/R_p = 1/6 + 1/12",
            "forbidden_answer_tokens": ["4"],
            "mode": "guided_practice",
        },
    )
    assert r_create.status_code == 200

    # Spoken Hindi misconception step via API
    r_step = client.post(
        "/api/v4/sessions/s_practice/steps",
        json={
            "utterance_or_expression": "R_p बराबर अठारह",
            "is_spoken_utterance": True,
            "parallel_resistors": [6.0, 12.0],
        },
    )
    assert r_step.status_code == 200
    body = r_step.json()
    assert body["step"]["is_mathematically_valid"] is False
    assert body["step"]["misconception_code"] == "PARALLEL_SERIES_CONFUSION"
    assert "4" not in body["step"]["answer_blind_hint"]

    # Exam-mode session rejects /hint with HTTP 403
    client.post(
        "/api/v4/sessions",
        json={
            "session_id": "s_exam",
            "pack_id": "p1",
            "title": "CBSE Exam",
            "locale": "hi",
            "allowed_symbols": ["R_p"],
            "initial_expression": "1/R_p = 1/6 + 1/12",
            "mode": "exam_slate",
        },
    )
    r_hint = client.post("/api/v4/sessions/s_exam/hint")
    assert r_hint.status_code == 403

    r_exp = client.get("/api/v4/sessions/s_exam/export")
    assert r_exp.status_code == 200
    # Contract change (v5): nobody has certified this tool, so the export no longer says so.
    assert "OFFLINE ASSESSMENT SLATE" in r_exp.json()["teacher_print_html"]
    assert "CERTIFIED" not in r_exp.json()["teacher_print_html"]


# ============================================================================
# 8. PERFORMANCE TESTS (Local AST Diff + Verbalization Latency < 10 ms)
# ============================================================================
def test_performance_step_diff_and_verbalizer_latency() -> None:
    ast_a = parse_equation_to_ast("1/R_p = 1/6 + 1/12", ["R_p"])
    ast_b = parse_equation_to_ast("1/R_p = 3/12", ["R_p"])
    timings_ms: list[float] = []
    for _ in range(50):
        t0 = time.perf_counter()
        compute_concise_step_diff(ast_a, ast_b, LocaleCode.HI)
        verbalize_ast(ast_b, LocaleCode.TA, fold_chunks=False)
        timings_ms.append((time.perf_counter() - t0) * 1000.0)
    timings_ms.sort()
    p95_ms = timings_ms[int(0.95 * len(timings_ms))]
    assert p95_ms < 10.0, f"Expected p95 < 10ms, measured {p95_ms:.3f}ms"
