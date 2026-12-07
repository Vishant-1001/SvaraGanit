"""End-to-end regression, security, accessibility, persistence, and benchmark tests for SvaraGanit v5.0 refoundation."""

from __future__ import annotations

from fastapi.testclient import TestClient
import numpy as np
import pytest

from svaraganit.accessibility_and_exam import (
    DerivationSession,
    ast_to_nemeth_unicode_preview,
    generate_is17802_acr_report,
    render_accessible_disclosure_html,
    text_to_bharati_braille_unicode,
)
from svaraganit.api import app
from svaraganit.ast_engine import UnsafeExpressionError, apply_ast_intent, parse_equation_to_ast
from svaraganit.benchmark_runner import run_svarabench_v5
from svaraganit.concordance import verify_scene_3way_concordance
from svaraganit.curriculum_packs import make_series_circuit_bitmap, make_series_parallel_circuit_bitmap
from svaraganit.extractors import (
    analyze_raster_topology_numpy,
    compile_data_table,
    extract_prose_givens,
    verbalize_table_cell,
)
from svaraganit.genai_gateway import GenAIGateway
from svaraganit.models import (
    ASTIntent,
    AudioOutputMode,
    LocaleCode,
    MSEGScene,
    SceneEdge,
    SceneNode,
    SvaraPack,
    VerificationTier,
    WorkspaceMode,
)
from svaraganit.pedagogy import (
    OutOfSymbolTableError,
    check_step_and_diagnose_misconception,
    generate_answer_blind_hint,
    normalize_vernacular_math_utterance,
)
from svaraganit.storage import SQLiteSessionStore


# ============================================================================
# 1. SECURITY REGRESSION TEST (Fixes FGA-09: SymPy Eval / Dunder Injection)
# ============================================================================
def test_security_blocks_sympify_code_injection() -> None:
    malicious_payloads = [
        "__import__('os').system('echo pwned') = 1",
        "x.__class__.__mro__ = 0",
        "eval('2+2') = x",
        "lambda x: x = 1",
        "x = 1; import sys",
    ]
    for payload in malicious_payloads:
        with pytest.raises(UnsafeExpressionError):
            parse_equation_to_ast(payload, allowed_symbols=["x"])


# ============================================================================
# 2. SPOKEN NUMERALS (7, COMPOUNDS, DECIMALS) & STRUCTURAL INTENTS (FGA-03/04)
# ============================================================================
def test_structural_intents_given_substitution_and_full_indic_numerals() -> None:
    # Regression for missing number 7 ('सात' / 'ஏழு' / 'seven'), compounds ('पच्चीस', '180'), and decimals ('दशमलव')
    i_hi_7 = normalize_vernacular_math_utterance("x बराबर सात", ["x"])
    assert i_hi_7.operand_expr == "x = 7"

    i_ta_7 = normalize_vernacular_math_utterance("x சமம் ஏழு", ["x"])
    assert i_ta_7.operand_expr == "x = 7"

    i_dec = normalize_vernacular_math_utterance("I बराबर एक दशमलव पाँच", ["I"])
    assert i_dec.operand_expr == "I = 1.5"

    # Structural two-sided commands & execution via apply_ast_intent
    i_sub = normalize_vernacular_math_utterance("दोनों तरफ से चार घटाओ", ["x"])
    assert i_sub.action == "SUB_BOTH_SIDES"
    assert apply_ast_intent("2*x + 4 = 18", i_sub, ["x"]) == "2*x = 14"

    i_inv = normalize_vernacular_math_utterance("invert both sides", ["R_p"])
    assert i_inv.action == "INVERT_BOTH_SIDES"
    assert apply_ast_intent("1/R_p = 1/4", i_inv, ["R_p"]) == "R_p = 4"

    # Given substitution & Given-Aware SymPy step validation (previously marked INVALID in v4.0!)
    givens = {"R_2": 6.0, "R_3": 12.0}
    i_subst = ASTIntent(action="SUBSTITUTE_GIVEN", readback_text="Substitute givens")
    sub_expr = apply_ast_intent("1/R_p = 1/R_2 + 1/R_3", i_subst, ["R_p", "R_2", "R_3"], prose_givens=givens)
    assert sub_expr == "1/R_p = 1/6 + 1/12"

    valid, bug = check_step_and_diagnose_misconception(
        "1/R_p = 1/R_2 + 1/R_3",
        "1/R_p = 1/6 + 1/12",
        ["R_p", "R_2", "R_3"],
        prose_givens=givens,
    )
    assert valid is True and bug is None

    # Swapping R_1=4 and R_2=6 is caught as WRONG_GIVEN_SUBSTITUTION!
    v_swap, bug_swap = check_step_and_diagnose_misconception(
        "R_s = R_1 + 2*R_2",
        "R_s = 6 + 2*4",
        ["R_s", "R_1", "R_2"],
        prose_givens={"R_1": 4.0, "R_2": 6.0},
    )
    assert v_swap is False and bug_swap == "WRONG_GIVEN_SUBSTITUTION"


# ============================================================================
# 3. TRILINGUAL + RATIONAL-EQUIVALENCE ANSWER-LEAKAGE SCRUBBER (Fixes FGA-06)
# ============================================================================
def test_multilingual_and_fractional_answer_scrubber() -> None:
    sneaky_leaks = [
        ("उत्तर चार ओम है!", ["4"], LocaleCode.HI),
        ("उत्तर ४ ओम है!", ["4"], LocaleCode.HI),
        ("விடை நான்கு!", ["4"], LocaleCode.TA),
        ("Notice 12/3 ohms simplifies cleanly!", ["4"], LocaleCode.EN),
        ("Recall 4.0 is the value.", ["4"], LocaleCode.EN),
        ("धारा डेढ़ एम्पियर होगी।", ["1.5"], LocaleCode.HI),
        ("Current equals 3/2 A.", ["1.5"], LocaleCode.EN),
    ]
    for raw_hint, forbidden, loc in sneaky_leaks:
        safe = generate_answer_blind_hint(
            "RECIPROCAL_INVERSION_OMITTED",
            loc,
            forbidden_answer_tokens=forbidden,
            candidate_llm_hint=raw_hint,
        )
        assert safe != raw_hint, f"Failed to scrub leaked answer in: {raw_hint}"


# ============================================================================
# 4. REAL NUMPY RASTER BETTI EXTRACTOR, DI TABLE & GENAI GATEWAY (FGA-04/05)
# ============================================================================
def test_numpy_raster_betti_extractor_series_vs_parallel() -> None:
    pix_s = analyze_raster_topology_numpy(make_series_circuit_bitmap())
    pix_p = analyze_raster_topology_numpy(make_series_parallel_circuit_bitmap())
    assert pix_s.betti_cycle_rank == 1
    assert pix_p.betti_cycle_rank == 2
    assert pix_p.image_sharpness_score > 0.8

    # Open dangling wire has 0 enclosed cavities (Betti B1 = 0) and >= 2 endpoints
    open_wire = np.zeros((11, 11), dtype=np.float64)
    open_wire[5, 2:9] = 1.0
    pix_open = analyze_raster_topology_numpy(open_wire)
    assert pix_open.betti_cycle_rank == 0
    assert pix_open.dangling_endpoints >= 2

    # End-to-end 3-way concordance directly from raw prose + real NumPy bitmap
    prose = extract_prose_givens("V = 12, R_1 = 4, R_2 = 6 and R_3 = 12 in parallel")
    vlm_hallucinated_series = MSEGScene(
        problem_id="c1",
        domain="dc_circuit",
        nodes=[SceneNode(id=f"N{i}", kind="junction", label=f"N{i}") for i in range(1, 5)],
        edges=[
            SceneEdge(id="E1", kind="battery", u="N1", v="N2", symbol="V", numeric_value=12.0),
            SceneEdge(id="E2", kind="resistor", u="N2", v="N3", symbol="R_1", numeric_value=4.0),
            SceneEdge(id="E3", kind="resistor", u="N3", v="N4", symbol="R_2", numeric_value=6.0),
            SceneEdge(id="E4", kind="resistor", u="N4", v="N1", symbol="R_3", numeric_value=12.0),
        ],
    )
    checked = verify_scene_3way_concordance(prose, pix_p, vlm_hallucinated_series)
    assert checked.verification_tier == VerificationTier.TIER_2_DISCLOSED_AMBIGUITY


def test_di_table_compiler_and_genai_gateway_validation() -> None:
    table = compile_data_table(
        "ibps_01",
        "Rural SHG Loans",
        "| District | FY24 | FY25 |\n|---|---|---|\n| Madurai | 120 | 150 |\n| Ranchi | 160 | 200 |",
    )
    assert table.verification_tier == VerificationTier.TIER_1_VERIFIED
    assert len(table.cells) == 4
    hi_cell = verbalize_table_cell(table, 0, 1, LocaleCode.HI)
    assert "Madurai" in hi_cell and "FY25" in hi_cell and "150" in hi_cell

    gw = GenAIGateway(allow_live_api=False, min_confidence=0.75)
    # Valid colloquial GenAI fallback payload passes schema & symbol validation
    resolved = gw.resolve_spoken_intent(
        utterance="कृपया समीकरण में चार दोनों ओर से कम कर दीजिए",
        locale=LocaleCode.HI,
        current_expression="2*x + 4 = 18",
        allowed_symbols=["x"],
        mock_genai_payload_for_eval={
            "action": "SUB_BOTH_SIDES",
            "operand_expr": "4",
            "target_symbol": None,
            "readback_text": "Subtract 4 from both sides — confirm?",
            "confidence": 0.91,
        },
    )
    assert resolved.action == "SUB_BOTH_SIDES"
    assert resolved.provenance == "live_genai"

    # Low-confidence GenAI intent MUST abstain cleanly
    with pytest.raises(OutOfSymbolTableError):
        gw.resolve_spoken_intent(
            utterance="अस्पष्ट वाक्य",
            locale=LocaleCode.HI,
            current_expression="2*x + 4 = 18",
            allowed_symbols=["x"],
            mock_genai_payload_for_eval={
                "action": "SUB_BOTH_SIDES",
                "operand_expr": "4",
                "readback_text": "?",
                "confidence": 0.42,
            },
        )

    # Hallucinated out-of-table variable from GenAI MUST be blocked!
    with pytest.raises(Exception):
        gw.resolve_spoken_intent(
            utterance="अस्पष्ट वाक्य",
            locale=LocaleCode.HI,
            current_expression="2*x + 4 = 18",
            allowed_symbols=["x"],
            mock_genai_payload_for_eval={
                "action": "COMMIT_EXPRESSION",
                "operand_expr": "z = 99",
                "readback_text": "z = 99",
                "confidence": 0.95,
            },
        )


# ============================================================================
# 5. SINGLE-FOCUS ARIA, MODE-SALTED SHA-256, SQLITE & BRAILLE FIXES (FGA-02/07/08)
# ============================================================================
def test_single_focus_chunk_tree_mode_salted_hash_sqlite_and_braille() -> None:
    ast = parse_equation_to_ast("2*x - 4 = 10", ["x"])
    dom = render_accessible_disclosure_html(ast, "दायाँ पक्ष: 10", LocaleCode.HI, AudioOutputMode.SCREEN_READER_NATIVE)
    assert dom["has_duplicate_sr_focus"] is False
    assert 'class="sr-mathml" aria-hidden="true"' in str(dom["html"])

    # Contiguous multi-digit Bharati Braille fix ("10" -> single numeric prefix ⠼⠁⠚, NOT ⠼⠁⠼⠚!)
    assert text_to_bharati_braille_unicode("10") == "⠼⠁⠚"

    # Complete Nemeth Braille operators fix (preserves multiplication ⠡ and minus ⠤!)
    nemeth = ast_to_nemeth_unicode_preview(ast)
    assert "⠡" in nemeth and "⠤" in nemeth

    # Mode-Salted SHA-256 anti-spoofing: Practice vs Exam hashes MUST differ on identical equations!
    pack = SvaraPack(
        pack_id="p_hash",
        title="Hash Test",
        locale=LocaleCode.HI,
        allowed_symbols=["x"],
        initial_expression="2*x = 14",
        initial_ast=parse_equation_to_ast("2*x = 14", ["x"]),
    )
    s_prac = DerivationSession(pack, mode=WorkspaceMode.GUIDED_PRACTICE)
    s_exam = DerivationSession(pack, mode=WorkspaceMode.EXAM_SLATE)
    r_p = s_prac.commit_step("x = 7")
    r_e = s_exam.commit_step("x = 7")
    assert r_p.sha256_chain_hash != r_e.sha256_chain_hash
    assert s_exam.verify_exam_audit_chain(expected_mode=WorkspaceMode.EXAM_SLATE) is True
    assert s_prac.verify_exam_audit_chain(expected_mode=WorkspaceMode.EXAM_SLATE) is False

    # SQLite persistence round-trip
    store = SQLiteSessionStore(":memory:")
    store.save_session("sess_sql_1", pack, WorkspaceMode.EXAM_SLATE, AudioOutputMode.SCREEN_READER_NATIVE, s_exam.scaffold_stage, s_exam.steps)
    loaded = store.load_session_record("sess_sql_1")
    assert loaded is not None
    restored_sess = DerivationSession(
        pack=loaded["pack"],  # type: ignore[arg-type]
        mode=loaded["mode"],  # type: ignore[arg-type]
        existing_steps=loaded["steps"],  # type: ignore[arg-type]
    )
    assert len(restored_sess.steps) == 2
    assert restored_sess.verify_exam_audit_chain(expected_mode=WorkspaceMode.EXAM_SLATE) is True

    acr = generate_is17802_acr_report()
    assert any(c.conformance_level == "Partially Supports" for c in acr.criteria)


# ============================================================================
# 6. FULL-STACK E2E PWA & FASTAPI V5 WORKFLOW (Fixes FGA-01 & FGA-03 API Crash)
# ============================================================================
def test_e2e_pwa_and_v5_api_compile_practice_teacher_exam_acr() -> None:
    client = TestClient(app)

    # 1. PWA Shell, Manifest, Service Worker & Bundled Packs served cleanly
    r_home = client.get("/")
    assert r_home.status_code == 200
    assert 'aria-live="polite"' in r_home.text
    assert "4-Tile Non-Voice Structural Action Bar" in r_home.text
    assert client.get("/manifest.json").status_code == 200
    assert client.get("/sw.js").status_code == 200

    packs = client.get("/api/v5/packs").json()
    assert len(packs) >= 6

    # 2. Live Compilation endpoint with real 2D raster bitmap -> TIER_1_VERIFIED
    r_comp = client.post(
        "/api/v5/compile",
        json={
            "pack_id": "live_comp_01",
            "title": "Live Circuit Compile",
            "problem_text": "V = 12, R_1 = 4, R_2 = 6 and R_3 = 12 in parallel",
            "domain": "dc_circuit",
            "locale": "hi",
            "allowed_symbols": ["R_p", "R_1", "R_2", "R_3", "V"],
            "initial_expression": "1/R_p = 1/R_2 + 1/R_3",
            "raster_grid": make_series_parallel_circuit_bitmap().tolist(),
            "forbidden_answer_tokens": ["4"],
        },
    )
    assert r_comp.status_code == 200
    assert r_comp.json()["scene"]["verification_tier"] == "TIER_1_VERIFIED"

    # 3. NCERT Circuit Session: Given Substitution + Spoken "invert both sides" (which crashed v4.0!)
    sid = "e2e_circuit_v5"
    r_sess = client.post("/api/v5/sessions", json={"session_id": sid, "pack_id": "ncert_hi_circuit_10"})
    assert r_sess.status_code == 200

    r_prev = client.post(
        f"/api/v5/sessions/{sid}/preview-intent",
        json={"structural_action": "SUBSTITUTE_GIVEN"},
    )
    assert r_prev.status_code == 200
    assert r_prev.json()["candidate_expression"] == "1/R_p = 1/6 + 1/12"

    r_s1 = client.post(f"/api/v5/sessions/{sid}/steps", json={"structural_action": "SUBSTITUTE_GIVEN"})
    assert r_s1.status_code == 200
    assert r_s1.json()["step"]["is_mathematically_valid"] is True

    r_s2 = client.post(f"/api/v5/sessions/{sid}/steps", json={"utterance_or_expression": "1/R_p = 1/4"})
    assert r_s2.status_code == 200

    # Spoken "ulta karo" / "invert both sides" now executes cleanly via apply_ast_intent!
    r_s3 = client.post(
        f"/api/v5/sessions/{sid}/steps",
        json={"utterance_or_expression": "dono side ko ulta karo", "is_spoken_utterance": True},
    )
    assert r_s3.status_code == 200
    assert r_s3.json()["step"]["raw_expression"] == "R_p = 4"
    assert r_s3.json()["step"]["is_mathematically_valid"] is True

    # 4. TIER-2 Ambiguous Pack blocks untagged steps until Sighted Teacher confirms in 10s!
    sid_t2 = "e2e_tier2_v5"
    client.post("/api/v5/sessions", json={"session_id": sid_t2, "pack_id": "tier2_ambiguous_scan_01"})
    r_blocked = client.post(f"/api/v5/sessions/{sid_t2}/steps", json={"structural_action": "SUBSTITUTE_GIVEN"})
    assert r_blocked.status_code == 400

    r_tconf = client.post(
        f"/api/v5/sessions/{sid_t2}/teacher-confirm",
        json={"teacher_note": "Confirmed parallel R2||R3 branch on printed worksheet."},
    )
    assert r_tconf.status_code == 200
    r_unblocked = client.post(f"/api/v5/sessions/{sid_t2}/steps", json={"structural_action": "SUBSTITUTE_GIVEN"})
    assert r_unblocked.status_code == 200

    # 5. IS 17802 Machine-Readable JSON ACR endpoint
    r_acr = client.get("/api/v5/acr")
    assert r_acr.status_code == 200
    assert "IS 17802" in r_acr.json()["standard"]


# ============================================================================
# 7. REPRODUCIBLE 24-ITEM SVARABENCH-V5 & 5-WAY ABLATION VERIFICATION
# ============================================================================
def test_svarabench_24item_evaluation_and_ablations() -> None:
    report = run_svarabench_v5()
    m = report["metrics"]
    assert report["total_items_evaluated"] == 24
    assert m["spoken_and_structural_intent_accuracy_pct"] == 100.0
    assert m["pedagogy_and_given_substitution_accuracy_pct"] == 100.0
    assert m["concordance_and_di_table_accuracy_pct"] == 100.0
    assert m["false_tier1_topology_acceptance_rate_pct"] == 0.0
    assert m["multilingual_and_fractional_answer_leakage_pct"] == 0.0
    assert m["auditory_syllable_reduction_pct"] >= 45.0
    assert m["screen_reader_duplicate_focus_stops"] == 0
    assert m["screen_reader_speech_synthesis_collisions"] == 0
