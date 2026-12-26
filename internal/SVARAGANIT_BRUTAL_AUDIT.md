# SvaraGanit: brutal audit

23 December 2026. "Original" means commit `75119e5`, just before this redesign.

## Verdict on the original

Sound engineering around an unfocused product. It served school students and job-exam candidates, with algebra, circuits, triangles, tables, an exam slate and Braille. Only 3 of its 10 problems were algebra, though algebra was its strongest part. It accepted ordinary textbook questions it could not finish. No blind person had used it, and live Gemini had never been run. **Those last two are still true.**

## What really worked

| Real | Weaker than it looked |
|---|---|
| Exact step checking, offline, in two agreeing engines | Figures: clean drawings only |
| Keyboard-only solving in three languages | Photo reading: stand-in for Gemini only |
| Offline start with the server stopped | Assessment slate: locks only this app |
| Private profiles and erasing | Braille: no reader or transcriber had checked it |

## Issue register

| # | Severity | Area | Issue | State |
|---|---|---|---|---|
| 1 | Critical | Evidence | No blind learner or screen reader has tested it | **Open** |
| 2 | Critical | AI | Live Gemini never run, so photo accuracy is unknown | **Open** |
| 3 | High | Maths | Quadratics accepted, then correct answers such as x = 2 marked wrong | Fixed: refused at the start |
| 4 | High | Maths | Second equation of a pair silently dropped | Fixed: refused at the start |
| 5 | High | Product | Two users, five subjects, no main task | Fixed: one of each |
| 6 | High | Photo | Sharp photo with little print called blurred or empty; "empty" was a dead end | Fixed; very small print can still be misjudged |
| 7 | High | Maths | "If 3x − 5 = 16, find x." not understood | Fixed |
| 8 | High | AI | Both readings can share a mistake and nothing is flagged | **Open**: measure it with `photobench.py` |
| 9 | Medium | Accessibility | Current line far from the actions | Fixed: beside them, and `Alt+8` |
| 10 | Medium | Teaching | Hint named the wrong next move for fractions and unknowns on both sides | Fixed |
| 11 | Medium | Accessibility | A Tamil announcement replaced the maths with a placeholder | Fixed |
| 12 | Medium | Language | Hindi and Tamil wording unreviewed | **Open** |
| 13 | Medium | Accessibility | No help aiming the camera | **Open** |
| 14 | Medium | Security | No login or request limits for public hosting | **Open**: local use only |
| 15 | Medium | Architecture | Two engines, and switched-off code still to maintain | Accepted |
| 16 | Low | Security | Pillow 13.0.0 has advisory CVE-2026-137940 | Not reachable: only PNG and JPEG are opened and `ImageMath` is never used. No fixed release existed on 23 December |
| 17 | Low | UX | Jargon ("Inspect Raw MathML") and a button that could not do anything | Fixed |

## The eight historical defects

| Defect | Finding now |
|---|---|
| FGA-01 No usable app | Fixed. A complete web app exists, untested with a screen reader |
| FGA-02 Double speech | Fixed in the page structure. Needs a real screen reader to confirm |
| FGA-03 Actions not carried out | Fixed. Adding, multiplying, flipping and substituting run in both engines |
| FGA-04 Numbers, languages and AI | Number words 0 to 9999 work in three languages. AI is connected but not run live |
| FGA-05 Tables and figures | Was fixed for clean drawings. Now outside the product |
| FGA-06 Answers leaking from hints | Fixed for fractions, decimals and number words in 8 of 8 probes. Unusual wording can still slip through |
| FGA-07 Exam state | Was fixed. The slate is now removed, because no exam body accepts it |
| FGA-08 Braille | Compared with other software, never with a reader. Now removed |

## Competitive and commercial weaknesses

- Showing differences between AI readings is published research, not our invention.
- Step checking and spoken maths each exist elsewhere. Only the combination, in Hindi and Tamil, looks open.
- If MathCAT adds Hindi and Tamil, part of our advantage goes.
- No buyer has been asked. Vision Empower already serves the same schools.

## 26 questions from a demanding judge

| # | Question | Answer |
|---|---|---|
| 1 | Significant problem? | Yes, though our evidence on Indian students is thin |
| 2 | Underserved? | Probably. We found no Hindi or Tamil product for the whole task |
| 3 | Right user? | Reasonable, but unconfirmed by any student |
| 4 | Would they want it? | Unknown |
| 5 | More independence? | By design for typed questions. For photos, a doubt may still need another person |
| 6 | Coherent? | Yes, now |
| 7 | Exceptional workflow? | Good. "Exceptional" needs users to say so |
| 8 | Every feature justified? | Mostly. Voice is the weakest |
| 9 | Complexity controlled? | In the app, yes. Old server code remains |
| 10 | Easy to understand? | Yes, in one sentence |
| 11 | Maths trustworthy? | Within linear equations, yes: 2,800 random steps with no wrong verdict |
| 12 | Does AI add value? | Yes in principle: it opens the printed page. Unproven live |
| 13 | Accessible architecture? | Sound on automated tests |
| 14 | Realistic conditions? | Not tested on a budget phone |
| 15 | Offline claims? | Defensible: tested with the server stopped. Photos need a connection |
| 16 | Better than alternatives? | Plausible; no side-by-side comparison |
| 17 | Can the difference be shown? | Yes, in about a minute, if live Gemini works |
| 18 | Novelty justified? | Only the combination, stated as "we found none" |
| 19 | Credible buyer? | Schools and NGOs are plausible; none contacted |
| 20 | Realistic business model? | A pilot is realistic. Prices are unknown |
| 21 | Affordable? | Likely, since solving costs nothing to run. Photo cost is unmeasured |
| 22 | Sustainable? | Depends on a partner |
| 23 | Fits the problem statement? | Yes |
| 24 | Compelling impact? | Not yet: no learner results |
| 25 | What would sink it? | "Has a blind person used this?" and "Show me Gemini, live" |
| 26 | What would lift it? | A blind student solving a photographed question on video, with honest numbers |

## Score

This is our own scale, not the contest's.

| Dimension | Out of | Original | Now | Why |
|---|---:|---:|---:|---|
| Problem significance | 15 | 12 | 12 | Unchanged |
| Human-centred design | 15 | 6 | 9 | One clear task, but no users involved |
| Accessibility | 15 | 7 | 9 | Better order and access to the line; no screen reader used |
| GenAI | 10 | 4 | 5 | Better handling of doubt; never run live |
| Technical execution | 15 | 11 | 13 | Dead ends closed, independent checking added |
| Innovation | 10 | 4 | 5 | Clearer combination, prior art credited |
| Impact shown | 10 | 1 | 1 | None measured |
| Sustainability | 10 | 3 | 4 | Clearer buyer, still untested |
| **Total** | **100** | **48** | **58** | |

**Readiness:** the software is ready for a first trial with learners and for a typed-question demo. It is not ready to claim impact or photo accuracy. The remaining marks come from people and live tests, not from more code.
