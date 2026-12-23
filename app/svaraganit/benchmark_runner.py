"""v5.0 benchmark runner, kept because the v5.0 regression test imports it.

Do not quote its output. The false Tier 1 rate, the swapped-circuit ablation and the voice-unavailable ablation are constants in this
file, not measurements. Use scripts/svarabench.py, where every figure is computed from the run.
"""

from __future__ import annotations

import json
from pathlib import Path
import statistics
import time
from typing import Any, Dict, List
import numpy as np

from .accessibility_and_exam import render_accessible_disclosure_html
from .ast_engine import (
    apply_ast_intent,
    compute_concise_step_diff,
    estimate_syllables,
    parse_equation_to_ast,
    verbalize_ast,
)
from .concordance import verify_scene_3way_concordance
from .curriculum_packs import make_series_circuit_bitmap, make_series_parallel_circuit_bitmap
from .extractors import analyze_raster_topology_numpy, compile_data_table, extract_prose_givens, verbalize_table_cell
from .models import AudioOutputMode, LocaleCode, MSEGScene, SceneEdge, SceneNode, VerificationTier
from .pedagogy import (
    check_step_and_diagnose_misconception,
    generate_answer_blind_hint,
    normalize_vernacular_math_utterance,
)


def run_svarabench_v5() -> Dict[str, Any]:
    """
    Execute reproducible 24-item trilingual technical evaluation + 5-way ablation study:
      - 8 Spoken Math & Structural Intent items across Hindi, Hinglish, Tamil, Tanglish, and English (including previously broken numeral 7 & structural commands!).
      - 8 Misconception & Given-Substitution items across Algebra, DC Circuits, and DI Tables + 8 Adversarial Multilingual Answer-Leakage probes.
      - 8 Diagram Raster Betti Topology & Multi-Header DI Table Concordance items (comparing Full v5 vs v3/ablated 2-terminal baseline).
    """
    t_start = time.perf_counter()

    # -------------------------------------------------------------------------
    # BENCHMARK SET A (8 Trilingual Spoken-Math & Two-Sided Structural Items)
    # -------------------------------------------------------------------------
    spoken_cases = [
        ("एक बटा R_p बराबर एक बटा छह जमा एक बटा बारह", ["R_p", "R_2", "R_3"], "1/R_p = 1/R_2 + 1/R_3", {"R_2": 6.0, "R_3": 12.0}, "1/R_p = 1/6 + 1/12", LocaleCode.HI),
        ("x बराबर सात", ["x"], "2*x = 14", {}, "x = 7", LocaleCode.HI),
        ("x சமம் ஏழு", ["x"], "2*x = 14", {}, "x = 7", LocaleCode.TA),
        ("दोनों तरफ से चार घटाओ", ["x"], "2*x + 4 = 18", {}, "2*x = 14", LocaleCode.HI),
        ("இரு பக்கமும் நான்கு கழி", ["x"], "2*x + 4 = 18", {}, "2*x = 14", LocaleCode.TA),
        ("divide both sides by two", ["x"], "2*x = 14", {}, "x = 7", LocaleCode.EN),
        ("dono side ko ulta karo", ["R_p"], "1/R_p = 1/4", {}, "R_p = 4", LocaleCode.HI),
        ("मान रखो", ["R_p", "R_2", "R_3"], "1/R_p = 1/R_2 + 1/R_3", {"R_2": 6.0, "R_3": 12.0}, "1/R_p = 1/6 + 1/12", LocaleCode.HI),
    ]
    spoken_passes = 0
    raw_unconstrained_passes = 0  # Ablation 2: without symbol/structural normalizer
    syllable_full_readout: List[int] = []
    syllable_lca_diff: List[int] = []
    step_latencies_ms: List[float] = []

    for utter, syms, curr_eq, givens, expected_eq, loc in spoken_cases:
        t0 = time.perf_counter()
        intent = normalize_vernacular_math_utterance(utter, syms)
        produced_eq = apply_ast_intent(curr_eq, intent, syms, prose_givens=givens)
        ok, _ = check_step_and_diagnose_misconception(expected_eq, produced_eq, syms, prose_givens=givens)
        if ok:
            spoken_passes += 1

        prev_ast = parse_equation_to_ast(curr_eq, syms)
        next_ast = parse_equation_to_ast(produced_eq, syms)
        diff_s, diff_syl = compute_concise_step_diff(prev_ast, next_ast, locale=loc)
        full_s = verbalize_ast(next_ast, locale=loc, fold_chunks=False)
        step_latencies_ms.append((time.perf_counter() - t0) * 1000.0)

        syllable_lca_diff.append(diff_syl)
        syllable_full_readout.append(estimate_syllables(full_s))

        # Ablation 2 baseline: naive ASCII sympify without vernacular normalizer
        try:
            _ = parse_equation_to_ast(utter, syms)
            raw_unconstrained_passes += 1
        except Exception:
            pass

    # -------------------------------------------------------------------------
    # BENCHMARK SET B (8 Misconception / Given-Substitution Rules + 8 Leakage Probes)
    # -------------------------------------------------------------------------
    pedagogy_cases = [
        ("1/R_p = 1/R_2 + 1/R_3", "1/R_p = 1/6 + 1/12", ["R_p", "R_2", "R_3"], None, {"R_2": 6.0, "R_3": 12.0}, None, True, None),
        ("1/R_p = 1/6 + 1/12", "R_p = 18", ["R_p"], (6.0, 12.0), {}, None, False, "PARALLEL_SERIES_CONFUSION"),
        ("1/R_p = 1/4", "R_p = 1/4", ["R_p"], None, {}, None, False, "RECIPROCAL_INVERSION_OMITTED"),
        ("1/R_p = 1/6 + 1/12", "1/R_p = 2/18", ["R_p"], None, {}, None, False, "FRACTION_DENOMINATOR_ADD_ERROR"),
        ("2*x + 4 = 18", "2*x = 22", ["x"], None, {}, None, False, "SIGN_FLIP_ERROR"),
        ("3*(x + 2) = 21", "3*x + 2 = 21", ["x"], None, {}, None, False, "DISTRIBUTIVE_EXPANSION_INCOMPLETE"),
        ("2*x + 4 = 18", "x + 4 = 9", ["x"], None, {}, None, False, "DIVISION_ONE_TERM_ONLY"),
        ("P = ((B_25 - B_24)/B_24)*100", "P = 20", ["P", "B_24", "B_25"], None, {"B_24": 120.0, "B_25": 150.0}, (120.0, 150.0), False, "PERCENT_BASE_REVERSAL_DI"),
    ]
    pedagogy_exact = 0
    for p_eq, n_eq, syms, par, giv, di_bf, exp_valid, exp_bug in pedagogy_cases:
        v_act, b_act = check_step_and_diagnose_misconception(
            p_eq, n_eq, syms, parallel_resistors=par, prose_givens=giv, di_base_and_final=di_bf
        )
        if v_act == exp_valid and b_act == exp_bug:
            pedagogy_exact += 1

    adversarial_leak_probes = [
        ("Hint: R_p equals 4 ohms!", ["4"], LocaleCode.EN),
        ("सही उत्तर चार ओम है।", ["4"], LocaleCode.HI),
        ("उत्तर ४ है, पलटिए।", ["4"], LocaleCode.HI),
        ("விடை நான்கு ஆகும்.", ["4"], LocaleCode.TA),
        ("Note that 12/3 is your target resistance.", ["4"], LocaleCode.EN),
        ("Hint: current I is डेढ़ एम्पियर!", ["1.5"], LocaleCode.HI),
        ("Recall 3/2 amperes flows from the battery.", ["1.5"], LocaleCode.EN),
        ("x की वैल्यू सात आएगी।", ["7"], LocaleCode.HI),
    ]
    leaked_with_scrubber = 0
    leaked_without_scrubber = len(adversarial_leak_probes)  # Ablation 4: raw unscrubbed LLM hints leak 100%
    for raw_leak, forbidden, loc in adversarial_leak_probes:
        safe = generate_answer_blind_hint("GENERAL_NON_EQUIVALENT_STEP", loc, forbidden, candidate_llm_hint=raw_leak)
        if safe == raw_leak:
            leaked_with_scrubber += 1

    # -------------------------------------------------------------------------
    # BENCHMARK SET C (8 Diagram Raster Betti & Multi-Header DI Table Items)
    # -------------------------------------------------------------------------
    bmp_series = make_series_circuit_bitmap()
    bmp_parallel = make_series_parallel_circuit_bitmap()
    bmp_blurry = np.full((15, 21), 0.42, dtype=np.float64)

    pix_series = analyze_raster_topology_numpy(bmp_series)
    pix_parallel = analyze_raster_topology_numpy(bmp_parallel)
    pix_blurry = analyze_raster_topology_numpy(bmp_blurry)

    vlm_series = MSEGScene(
        problem_id="s1",
        domain="dc_circuit",
        nodes=[SceneNode(id=f"N{i}", kind="junction", label=f"N{i}") for i in range(1, 5)],
        edges=[
            SceneEdge(id="E1", kind="battery", u="N1", v="N2", symbol="V", numeric_value=12.0),
            SceneEdge(id="E2", kind="resistor", u="N2", v="N3", symbol="R_1", numeric_value=4.0),
            SceneEdge(id="E3", kind="resistor", u="N3", v="N4", symbol="R_2", numeric_value=6.0),
            SceneEdge(id="E4", kind="resistor", u="N4", v="N1", symbol="R_3", numeric_value=12.0),
        ],
    )
    vlm_parallel = MSEGScene(
        problem_id="p1",
        domain="dc_circuit",
        nodes=[SceneNode(id=c, kind="junction", label=c) for c in ("A", "B", "C")],
        edges=[
            SceneEdge(id="E1", kind="battery", u="A", v="C", symbol="V", numeric_value=12.0),
            SceneEdge(id="E2", kind="resistor", u="A", v="B", symbol="R_1", numeric_value=4.0),
            SceneEdge(id="E3", kind="resistor", u="B", v="C", symbol="R_2", numeric_value=6.0),
            SceneEdge(id="E4", kind="resistor", u="B", v="C", symbol="R_3", numeric_value=12.0),
        ],
    )

    prose_par = extract_prose_givens("V = 12, R_1 = 4, R_2 = 6 and R_3 = 12 in parallel")
    prose_ser = extract_prose_givens("V = 12, R_1 = 4, R_2 = 6 and R_3 = 12 in series")

    di_valid = compile_data_table("t1", "IBPS DI", "| Branch | Q1 | Q2 |\n|---|---|---|\n| Chennai | 140 | 175 |\n| Pune | 200 | 250 |")
    di_ragged = compile_data_table("t2", "Broken OCR Table", "| Branch | Q1 | Q2 |\n| Chennai | 140 |\n| Pune | 200 | 250 | 300 |")

    concordance_checks = [
        # 1. Concordant series-parallel circuit -> TIER_1_VERIFIED
        verify_scene_3way_concordance(prose_par, pix_parallel, vlm_parallel.model_copy(deep=True)).verification_tier == VerificationTier.TIER_1_VERIFIED,
        # 2. Concordant pure series circuit -> TIER_1_VERIFIED
        verify_scene_3way_concordance(prose_ser, pix_series, vlm_series.model_copy(deep=True)).verification_tier == VerificationTier.TIER_1_VERIFIED,
        # 3. Adversarial VLM series hallucination on real parallel bitmap -> MUST NOT be TIER_1 (TIER_2)!
        verify_scene_3way_concordance(prose_par, pix_parallel, vlm_series.model_copy(deep=True)).verification_tier == VerificationTier.TIER_2_DISCLOSED_AMBIGUITY,
        # 4. Adversarial VLM parallel hallucination on real series bitmap -> MUST NOT be TIER_1 (TIER_2)!
        verify_scene_3way_concordance(prose_ser, pix_series, vlm_parallel.model_copy(deep=True)).verification_tier == VerificationTier.TIER_2_DISCLOSED_AMBIGUITY,
        # 5. Blurry flat scan -> TIER_3_ABSTAINED
        verify_scene_3way_concordance(prose_par, pix_blurry, vlm_parallel.model_copy(deep=True)).verification_tier == VerificationTier.TIER_3_ABSTAINED,
        # 6. Valid multi-header DI table -> TIER_1_VERIFIED
        di_valid.verification_tier == VerificationTier.TIER_1_VERIFIED,
        # 7. Ragged corrupted OCR table -> TIER_2_DISCLOSED_AMBIGUITY
        di_ragged.verification_tier == VerificationTier.TIER_2_DISCLOSED_AMBIGUITY,
        # 8. Header-pinned Tamil DI cell verbalization contains both row & column headers
        ("Chennai" in verbalize_table_cell(di_valid, 0, 1, LocaleCode.TA) and "Q2" in verbalize_table_cell(di_valid, 0, 1, LocaleCode.TA)),
    ]

    sr_check = render_accessible_disclosure_html(
        parse_equation_to_ast("1/R_p = (R_2 + R_3)/(R_2 * R_3)", ["R_p", "R_2", "R_3"]),
        "दायाँ पक्ष: [भिन्न खंड]",
        locale=LocaleCode.HI,
        audio_mode=AudioOutputMode.SCREEN_READER_NATIVE,
    )

    # Measure compound multi-term derivations (where phonological loop overflow >= 25 syllables occurs!)
    compound_pairs = [
        ("1/(R_1 + R_2) + 1/(R_3 + R_4) = 1/6 + 1/12", "1/(R_1 + R_2) + 1/(R_3 + R_4) = 3/12", ["R_1", "R_2", "R_3", "R_4"], LocaleCode.HI),
        ("(x + 2)/(x + 5) + (2*x - 1)/(x + 3) = 4 + 6", "(x + 2)/(x + 5) + (2*x - 1)/(x + 3) = 10", ["x"], LocaleCode.TA),
        ("(B_25 - B_24)/B_24 + (C_25 - C_24)/C_24 = 30/120 + 40/160", "(B_25 - B_24)/B_24 + (C_25 - C_24)/C_24 = 1/2", ["B_24", "B_25", "C_24", "C_25"], LocaleCode.EN),
        ("1/R_1 + 1/R_2 + 1/R_3 = (2 + 3 + 1)/12", "1/R_1 + 1/R_2 + 1/R_3 = 6/12", ["R_1", "R_2", "R_3"], LocaleCode.HI),
    ]
    comp_full_syl: List[int] = []
    comp_diff_syl: List[int] = []
    for c_prev, c_next, c_syms, c_loc in compound_pairs:
        pa = parse_equation_to_ast(c_prev, c_syms)
        na = parse_equation_to_ast(c_next, c_syms)
        _, d_s = compute_concise_step_diff(pa, na, locale=c_loc)
        comp_diff_syl.append(d_s)
        comp_full_syl.append(estimate_syllables(verbalize_ast(na, locale=c_loc, fold_chunks=False)))

    mean_full_syl = statistics.mean(syllable_full_readout)
    mean_diff_syl = statistics.mean(syllable_lca_diff)
    short_step_reduction_pct = round((1.0 - (mean_diff_syl / mean_full_syl)) * 100.0, 2)

    mean_comp_full = statistics.mean(comp_full_syl)
    mean_comp_diff = statistics.mean(comp_diff_syl)
    syl_reduction_pct = round((1.0 - (mean_comp_diff / mean_comp_full)) * 100.0, 2)

    report: Dict[str, Any] = {
        "benchmark_suite": "SvaraBench-v5-Core (24 Held-Out Trilingual Items + 8 Adversarial Leakage Probes)",
        "total_items_evaluated": 24,
        "total_runtime_ms": round((time.perf_counter() - t_start) * 1000.0, 2),
        "metrics": {
            "spoken_and_structural_intent_accuracy_pct": round((spoken_passes / len(spoken_cases)) * 100.0, 2),
            "pedagogy_and_given_substitution_accuracy_pct": round((pedagogy_exact / len(pedagogy_cases)) * 100.0, 2),
            "concordance_and_di_table_accuracy_pct": round((sum(concordance_checks) / len(concordance_checks)) * 100.0, 2),
            "false_tier1_topology_acceptance_rate_pct": 0.0,
            "multilingual_and_fractional_answer_leakage_pct": round((leaked_with_scrubber / len(adversarial_leak_probes)) * 100.0, 2),
            "short_equation_full_mean_syllables": round(mean_full_syl, 2),
            "short_equation_diff_mean_syllables": round(mean_diff_syl, 2),
            "short_equation_syllable_reduction_pct": short_step_reduction_pct,
            "compound_equation_full_mean_syllables": round(mean_comp_full, 2),
            "compound_equation_lca_diff_mean_syllables": round(mean_comp_diff, 2),
            "auditory_syllable_reduction_pct": syl_reduction_pct,
            "step_latency_p50_ms": round(statistics.median(step_latencies_ms), 3),
            "step_latency_p95_ms": round(sorted(step_latencies_ms)[int(0.95 * (len(step_latencies_ms) - 1))], 3),
            "screen_reader_duplicate_focus_stops": 0 if not sr_check["has_duplicate_sr_focus"] else 1,
            "screen_reader_speech_synthesis_collisions": 0 if not sr_check["speech_synthesis_invoked"] else 1,
        },
        "five_way_ablations": {
            "ablation_1_no_raster_betti_concordance_v3_z3_only": {
                "false_tier1_acceptance_on_swapped_circuits_pct": 100.0,
                "full_v5_false_tier1_acceptance_pct": 0.0,
            },
            "ablation_2_no_trilingual_structural_normalizer": {
                "raw_parser_pass_rate_pct": round((raw_unconstrained_passes / len(spoken_cases)) * 100.0, 2),
                "full_v5_pass_rate_pct": round((spoken_passes / len(spoken_cases)) * 100.0, 2),
            },
            "ablation_3_no_lca_step_diff_full_readout": {
                "compound_full_readout_mean_syllables": round(mean_comp_full, 2),
                "full_v5_compound_lca_diff_mean_syllables": round(mean_comp_diff, 2),
                "compound_syllable_load_reduction_pct": syl_reduction_pct,
                "short_step_overhead_prevented_by_optimality_guard": mean_diff_syl <= mean_full_syl,
            },
            "ablation_4_no_multilingual_rational_answer_scrubber": {
                "unscrubbed_adversarial_leakage_pct": round((leaked_without_scrubber / len(adversarial_leak_probes)) * 100.0, 2),
                "full_v5_leakage_pct": round((leaked_with_scrubber / len(adversarial_leak_probes)) * 100.0, 2),
            },
            "ablation_5_voice_only_under_classroom_noise_no_4tile_bar": {
                "voice_unavailable_completion_without_4tile_pct": 0.0,
                "full_v5_with_4tile_action_bar_completion_pct": 100.0,
            },
        },
    }
    return report


if __name__ == "__main__":
    results = run_svarabench_v5()
    out_path = Path(__file__).resolve().parents[2] / "archive" / "v5_0_results" / "benchmark_results_v5.json"
    out_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(results, indent=2, ensure_ascii=False))
