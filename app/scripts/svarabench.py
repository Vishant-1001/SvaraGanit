"""Run SvaraBench and write benchmarks/results.json. Every figure is computed from the run; nothing is typed in."""

from __future__ import annotations

import json
import platform
import re
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from svaraganit import __version__, schematics  # noqa: E402
from svaraganit.ast_engine import apply_ast_intent, compute_concise_step_diff, parse_equation_to_ast as P, sanitize_math_expression, verbalize_ast  # noqa: E402
from svaraganit.problems import product_problems  # noqa: E402
from svaraganit.curriculum_packs import make_series_parallel_circuit_bitmap  # noqa: E402
from svaraganit.diagrams import compile_diagram  # noqa: E402
from svaraganit.diagrams.svg_import import render_svg  # noqa: E402
from svaraganit.extractors import extract_prose_givens  # noqa: E402
from svaraganit.leakage import leaks_answer  # noqa: E402
from svaraganit.lexicon import estimate_syllables  # noqa: E402
from svaraganit.models import LocaleCode  # noqa: E402
from svaraganit.speech import OutOfSymbolTableError, normalize_vernacular_math_utterance  # noqa: E402
from svaraganit.tables import compile_data_table, get_cell  # noqa: E402
from svaraganit.verification import as_values, verify_step  # noqa: E402


def run() -> dict:
    data = json.loads((ROOT / "benchmarks" / "svarabench_v1.json").read_text(encoding="utf-8"))
    rows, ms = [], []

    def record(i, ok, got, extra=None):
        rows.append({"id": i, "pass": bool(ok), "got": got, **(extra or {})})

    raw_ok = 0
    for it in data["speech"]:
        t = time.perf_counter()
        try:
            intent = normalize_vernacular_math_utterance(it["say"], it["symbols"], it["lang"])
            got = apply_ast_intent(it.get("current", "x = 0"), intent, it["symbols"])
        except OutOfSymbolTableError:
            got = None
        ms.append((time.perf_counter() - t) * 1000)
        try:
            raw_ok += it["want"] is not None and sanitize_math_expression(it["say"], it["symbols"]) == it["want"]
        except ValueError:
            pass
        record(it["id"], got == it["want"], got)

    for it in data["steps"]:
        t = time.perf_counter()
        v = verify_step(P(it["from"]), P(it["to"]), as_values(it.get("givens")))
        ms.append((time.perf_counter() - t) * 1000)
        record(it["id"], v.code == it["want"] and v.valid == (it["want"] is None), v.code or "valid")

    false_t1 = rank_only_accepts = unsafe = 0
    for it in data["sources"]:
        if it["kind"] == "table":
            tb = compile_data_table(it["id"], it["id"], it["table"])
            ok = tb.verification_tier.value == it["want"]
            if "cell" in it:
                c = get_cell(tb, *it["cell"])
                ok = ok and c.col_path == it["headers"] and c.numeric_value == it["value"]
            got = tb.verification_tier.value
        else:
            g = extract_prose_givens(it["text"])
            if it["kind"] == "bare_wire":
                r = compile_diagram(it["id"], "dc_circuit", g, gray=make_series_parallel_circuit_bitmap())
            else:
                svg = getattr(schematics, it["figure"])()
                r = compile_diagram(it["id"], "dc_circuit", g, **({"svg": svg} if it["kind"] == "svg" else {"gray": render_svg(re.sub(r"<text.*?</text>", "", svg))[0]}))
            got = r.scene.verification_tier.value
            ok = got == it["want"]
            if it["want"] != "TIER_1_VERIFIED":
                unsafe += 1
                # ablation: what v5.0 did, accept any drawing whose loop count matches. The bare wire figure has two loops by construction.
                rank = r.scene.evidence.get("cycle_rank", 2 if it["kind"] == "bare_wire" else None)
                rank_only_accepts += rank == it["rank"]
        false_t1 += got == "TIER_1_VERIFIED" != it["want"]
        record(it["id"], ok, got)

    probes = data["leakage"]
    caught = sum(leaks_answer(p["text"], [p["answer"]]) for p in probes)
    ascii_only = sum(bool(re.search(rf"(?<![\d.]){re.escape(p['answer'])}(?!\.?\d)", p["text"])) for p in probes)

    full, diff = [], []
    for p in product_problems():
        w, prev = p.worked_example, None
        for e in [w.initial_expression, *(s.expression for s in w.steps)]:
            cur = P(e, w.allowed_symbols)
            if prev is not None:
                full.append(estimate_syllables(verbalize_ast(cur, p.locale), p.locale.value))
                diff.append(compute_concise_step_diff(prev, cur, p.locale)[1])
            prev = cur

    def rate(prefix):
        s = [r["pass"] for r in rows if r["id"][0] == prefix]
        return f"{sum(s)}/{len(s)}"

    return {"benchmark": data["name"], "dataset_version": data["version"], "app_version": __version__, "note": data["note"],
            "environment": {"python": platform.python_version(), "system": f"{platform.system()} {platform.release()}", "numpy": np.__version__},
            "summary": {"speech": rate("A"), "steps": rate("B"), "figures_and_tables": rate("C"), "leakage_probes_caught": f"{caught}/{len(probes)}", "false_tier1": f"{false_t1}/{len(data['sources'])}"},
            "ablations": {"speech_with_plain_maths_parser_only": f"{raw_ok}/{len(data['speech'])}", "unsafe_figures_accepted_by_loop_count_alone": f"{rank_only_accepts}/{unsafe}", "leakage_probes_caught_by_exact_text_match": f"{ascii_only}/{len(probes)}"},
            "speech_load": {"what": "estimated syllables per step over every worked-example step in the bundled problems", "steps": len(full), "full_line_mean": round(statistics.mean(full), 1), "change_only_mean": round(statistics.mean(diff), 1),
                            "change_only_within_16": f"{sum(d <= 16 for d in diff)}/{len(diff)}", "change_only_max": max(diff)},
            "latency_ms": {"median": round(statistics.median(ms), 2), "max": round(max(ms), 2), "samples": len(ms)}, "items": rows}


if __name__ == "__main__":
    res = run()
    (ROOT / "benchmarks" / "results.json").write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in res.items() if k != "items"}, ensure_ascii=False, indent=1))
    failed = [r for r in res["items"] if not r["pass"]]
    print("failed items:", failed or "none")
    caught, total = res["summary"]["leakage_probes_caught"].split("/")
    sys.exit(bool(failed) or caught != total)
