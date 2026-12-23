# SvaraBench 1.0.0 results

The team that wrote the rules also wrote these 24 items, and faults they exposed were fixed. A perfect score therefore shows that known cases work. It does **not** estimate accuracy on new problems, and it says nothing about learning.

Run on 23 December 2026 with Python 3.12.10 on Windows 11. Every figure is computed by the runner.

| Set | Result |
|---|---|
| Spoken phrases in Hindi, Tamil and English | 8/8 |
| Right and wrong steps, with the correct mistake named | 8/8 |
| Figures and tables given the right tier | 8/8 |
| Unsafe figures or tables wrongly accepted as Tier 1 | 0 |
| Hints that give away the answer, caught | 8/8 |

## What each part adds

| Simpler method | Result |
|---|---|
| Speech through the ordinary maths parser | 0/8 |
| Accepting a figure when its loop count matches, as v5.0 did | 2 of 3 unsafe figures accepted |
| Finding answers by exact text match | 1/8 caught |

## Length of speech

Measured over 34 worked-example steps. Syllables are estimated by rule.

| | Syllables |
|---|---|
| Whole line, average | 12.2 |
| Changed part only, average | 9.7 |
| Changed part, longest | 16 |
| Changed part within the target of 16 | 34 of 34 steps |

These figures use the language each problem is written in. With the app set to Tamil, three steps of problems written in Hindi or English still take 17, 20 and 25 syllables. Very long lines of a learner's own can also go over.

Earlier the result was 29 of 34. Four steps were fixed by describing the move, for example "Both sides minus 6". The fifth went from 27 to 15: the same change of wording brought it to 17, and correcting the counter, which gave "is" two syllables, accounts for the rest.

## Speed

| Measure | Result | Target |
|---|---|---|
| Open the workspace, with the browser slowed 4 times | 24 to 78 ms | 1,500 ms |
| Start the app from scratch, with the browser slowed 4 times | 248 to 282 ms | 3,000 ms |
| Interpret or check one item on the server, median | about 3 ms | |

The slowed browser ran on a development PC with the server on the same machine. It is not a measurement on a budget phone or slow network.

## Run it again

```powershell
cd app
.venv\Scripts\python scripts\svarabench.py
```

Dataset: `app/benchmarks/svarabench_v1.json`. Results for each item: `app/benchmarks/results.json`.

The older `archive/v5_0_results/benchmark_results_v5.json` should not be quoted. Several of its figures, including the false-acceptance rate, were typed into the program rather than measured.
