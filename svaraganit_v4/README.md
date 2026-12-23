# SvaraGanit v5.0 (स्वरगणित)

SvaraGanit is a mathematics workspace for blind and low-vision learners in Classes 9 and 10 and for entrance-exam practice. A learner explores an equation, table or circuit part by part, writes one line at a time by keyboard, touch or voice, and hears what changed and whether the line follows. It works in Hindi, Tamil and Indian English, and it keeps working with no internet connection after the first visit.

**Not yet tested:** TalkBack, NVDA, blind or low-vision learners, and Google's live Gemini service. See [IMPLEMENTATION_STATUS.md](../IMPLEMENTATION_STATUS.md).

## Start

You need Windows with Python 3.12, and Edge or Chrome. From this folder:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start.ps1
```

Then open <http://localhost:8000>. On Linux or macOS, run `sh scripts/start.sh` (written but not run on those systems).

## Test

The tests also need Node 20 or later and installed Microsoft Edge.

```powershell
powershell -ExecutionPolicy Bypass -File scripts\test.ps1
```

This runs 245 tests and the benchmark in under two minutes.

## What is where

| Path | Contents |
|---|---|
| `svaraganit/` | Python server and the reference maths engine |
| `svaraganit/static/js/kernel.js` | The same engine in JavaScript, so learners can work offline |
| `scripts/build_shared_data.py` | Writes the word lists, translations and problems that both engines read. Rerun it after editing `curriculum_packs.py` or `scripts/interface_text.txt` |
| `scripts/svarabench.py`, `benchmarks/` | Benchmark runner, dataset and latest results |
| `tests/` | Unit, server, engine-agreement, browser, accessibility and offline tests |

## Documents

- [Status and audit](../IMPLEMENTATION_STATUS.md)
- [Changelog](../SVARAGANIT_IMPLEMENTATION_CHANGELOG.md)
- [Architecture](../SVARAGANIT_TECHNICAL_ARCHITECTURE_V5.md)
- [API](../SVARAGANIT_API_DOCUMENTATION.md)
- [Accessibility test report](../SVARAGANIT_ACCESSIBILITY_TEST_REPORT.md)
- [Offline test report](../SVARAGANIT_OFFLINE_TEST_REPORT.md)
- [Security report](../SVARAGANIT_SECURITY_REPORT.md)
- [Benchmark results](../SVARAGANIT_BENCHMARK_RESULTS.md)
- [Deployment guide](../SVARAGANIT_DEPLOYMENT_GUIDE.md)
- [Demo guide](../SVARAGANIT_DEMO_GUIDE.md)

`benchmark_results_v5.json` and `test_execution_report_v5.log` are records of the earlier v5.0 build. They do not describe this version.
