# SvaraGanit: evaluation report

Run on 26 December 2026 on Windows 11 with Python 3.12.10 and Microsoft Edge. Everything here is software testing by the team. **No learner has used the app, and live Gemini has never been run.**

## Summary

| Area | Result | What it does not show |
|---|---|---|
| Automated tests | 383 of 383 pass | Usability |
| Right or wrong lines, judged by separate arithmetic | 2,800 random steps, 0 wrong verdicts in either engine | Anything beyond linear equations of the generated kinds |
| Two engines agree | All compared inputs | That both are right |
| Teacher and student | A full exchange in two browsers, for both kinds of question | Real teachers, separate devices, or a whole class at once |
| Chemical equations | Both engines agree on 421 inputs; 6 known reactions balanced correctly | Ions, charges, or whether a reaction really happens |
| Team's benchmark | 24 of 24 items | Accuracy on new problems: we wrote the items and fixed what they exposed |
| Hints that give away the answer | 8 of 8 caught | Every possible wording |
| Photo reading by Gemini | **Not measured** | |
| Learning and independence | **Not measured** | |

## Maths

`test_independent_steps.py` makes 700 steps for each of 4 seeds. Some are right, and others have a wrong sign, number or multiplier. Plain fraction arithmetic decides the truth, without using any of the app's maths code.

Typical textbook wording was also tried:

| Question | Before | Now |
|---|---|---|
| "If 3x − 5 = 16, find x." | Not understood | Works |
| "Solve x + y = 10 and x − y = 4" | First equation kept, second silently dropped | Refused: more than one unknown |
| "Find the roots of x² − 5x + 6 = 0" | Accepted, then correct answers marked wrong | Refused: can have more than one answer |
| "2x + 1 = 2x + 3" | Accepted | Refused: no single answer |
| Factorise, simplify, inequalities, trigonometry, sums in words | "No equation found" | Same. With AI, a sum in words may become an equation |

## Photos

Tested with rendered pages and a local stand-in for Gemini.

- A difference is always put to the learner. The third reading shows a count and never selects an answer.
- Dark, blurred, empty and cut-off pictures are recognised in the test set.
- Testing exposed a serious fault: a sharp photo of one short equation was called blurred or empty, and "empty" offered no way to continue. Both are fixed, and the check now only advises. Very small print on an otherwise empty page can still be called empty.

**The main risk:** readings by the same model can share a mistake, and then nothing is flagged. `app/scripts/photobench.py` measures how often, using real photos and a Gemini key. It has not been run.

## Languages

The same journeys and all worked steps run in Hindi, Tamil and English. Fluent speakers have not reviewed the wording.

Estimated syllables after each of 51 worked steps:

| | Whole line | Change only |
|---|---|---|
| Average | 8.8 | 8.1 |
| Longest | not reported | 18 |
| Within the target of 16 | not reported | 50 of 51 |

The saving is about 8%. The earlier figure of 20% came from longer circuit and table problems. This is a convenience, not a headline.

## Offline and speed

The test stops the server process, then opens the app, lists 18 problems, solves one, reloads, types a new question, finishes a problem and saves the teacher page. All steps passed. When the server returned, the work was saved.

| Measure | Result |
|---|---|
| Start, with the browser slowed 4 times | 0.2 to 0.4 s plugged in, 1.1 s on battery |
| Open the workspace, slowed 4 times | 0.03 to 0.05 s plugged in, 0.3 s on battery |
| App size before compression | 400 KiB in 24 files |
| Effort to solve 5x − 2 = 3x + 8 in two typed lines | 16 key presses, 2 announcements |

These ran on a development PC, not a budget phone. The key count is a scripted best case, not a learner's result.

## Failures found in this round and fixed

- Work saved by the earlier version showed a raw code and could not be told apart. It is now listed separately and can be read and saved.
- Early dead ends for unsupported questions (table above).
- `x² = 9` was ignored by the Python engine but found by the browser. The new agreement test caught it.
- With fractions such as x/2 + x/3, or the unknown on both sides, the hint pointed at the wrong next move.
- One Tamil announcement replaced the maths with "[expression group]". Announcements now always say the maths.
- Offline, the end of a typed formula with several letters could be taken as a known value.

## Not tested

Teachers, whether the balance sounds are easy to understand, blind or low-vision learners, NVDA, TalkBack, Android, real microphones, real photos, live Gemini, many users at once, Linux and macOS.

## Run it again

```powershell
powershell -ExecutionPolicy Bypass -File app\scripts\test.ps1
```

It takes about a minute and a half plugged in, and several minutes on battery. Benchmark results are in `app/benchmarks/results.json`.
