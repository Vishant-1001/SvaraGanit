# SvaraGanit app

Start here for the code. The [main README](../README.md) describes the product.

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start.ps1
```

```powershell
powershell -ExecutionPolicy Bypass -File scripts\test.ps1
```

Starting needs Python 3.12. The tests also need Node 20 or later and Microsoft Edge. On Linux or macOS use `sh scripts/start.sh`, which has not been run on those systems.

| Path | Contents |
|---|---|
| `svaraganit/` | Python server and the reference maths engine |
| `svaraganit/problems.py` | The 18 practice problems |
| `svaraganit/genai_gateway.py` | Every request to Gemini, and the checks on its replies |
| `svaraganit/static/` | The web app |
| `svaraganit/static/js/kernel.js` | The maths engine in JavaScript, for offline use |
| `scripts/build_shared_data.py` | Writes the word lists, translations and problems both engines read. Rerun it after editing `problems.py` or `scripts/interface_text.txt` |
| `scripts/svarabench.py`, `benchmarks/` | Benchmark runner, dataset and results |
| `tests/` | Unit, server, engine-agreement, browser, accessibility and offline tests |

**Removed features:** tables, figures, Braille, the assessment slate and file import are outside the product. Their code answers "not in product" unless `SVARA_LAB=1` is set. Their tests still run.

`svaraganit/benchmark_runner.py` belongs to an earlier build and is kept only for an old test. Do not quote its output.
