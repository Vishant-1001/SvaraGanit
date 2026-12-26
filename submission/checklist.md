# GHCI 27: SvaraGanit submission checklist

Rules checked on the [official contest page](https://mycareernet.co/mycareernet/contests/AnitaB-org-India-GHCI-27-Hackathon-Human-Cen-324) on 23 December 2026. A tick means it was verified. Everything else is open.

## Key dates

| Date | Event |
|---|---|
| 11 to 13 December 2026 | Round 1, now closed |
| 16 December 2026 | Shortlist announced |
| **1 to 3 January 2027** | **Round 2 submission** |
| 11 January 2027 | Finalists announced |
| 20 January 2027 | Finale at KTPO, Bengaluru. The FAQ says 20 to 22 January, exact date to be announced |

## Team

- [ ] Round 1 was submitted and the team is shortlisted. Only shortlisted teams can enter Round 2.
- [ ] The team has 1 to 4 members, including at least one woman.
- [ ] Every member is in this team only.
- [ ] The Team Lead is available from 1 to 3 January. Only they can upload.

## Close these gaps first

- [ ] **Run live Gemini.** GenAI must be a core part of the solution, and ours has only been tested with a stand-in.
- [ ] **Use real course material in Hindi or Tamil.** The bundled problems are original. Check that you have the right to use any textbook content.
- [ ] **Try NVDA and TalkBack**, ideally with blind learners and their consent.
- [ ] **Get a before-and-after result** on access or comprehension from real use, even with a few people. Say how many.
- [ ] Have fluent Hindi and Tamil speakers check the wording.

## Code repository

- [ ] Photo reading scored on 15 to 20 real photos with live Gemini, using `app/scripts/photobench.py`. Report silent errors as well as successes.
- [x] Working app, with 383 passing tests and a one-command start.
- [x] No API keys found in the committed files.
- [x] Pinned packages install in a clean environment on Windows.
- [x] Pushed to <https://github.com/Vishant-1001/SvaraGanit>.
- [ ] **Judges can open the link.** On 23 December it could not be opened without signing in. Make it public or give the judges access, then test it in a private browser window.
- [ ] Before making it public, decide what should be visible. The audit, judge Q&A, competitor notes and pricing plans are together in `internal/`. Deleting the folder would still leave them in the history.
- [x] Packages, models and data are listed with their licences in [tools and data](../docs/tools-and-data.md).
- [ ] The team has completed the development tools section of that list, including any AI assistants used.
- [ ] The repository has a licence file, if you want others to reuse the code.

## Presentation (PPT)

- [ ] Solution overview and key features
- [ ] Technology and architecture: use the [architecture document](../docs/SVARAGANIT_FINAL_ARCHITECTURE.md)
- [ ] GenAI models and components: use the [GenAI document](../docs/genai.md). Say what has and has not been tested live
- [ ] Data sources and processing: use [tools and data](../docs/tools-and-data.md)
- [ ] Security, privacy and responsible AI: use the [security report](../docs/security-and-responsible-ai.md)
- [ ] Scalability and real-world use: use the [scalability document](../docs/scalability.md), with prices and margins marked as estimates
- [ ] Every number matches the [evaluation report](../docs/SVARAGANIT_EVALUATION_REPORT.md)

Save it as `submission/presentation.pptx`.

## Video

- [ ] 3 to 5 minutes, MP4, 100 MB or less, with clear audio
- [ ] Follows the [demo script](SVARAGANIT_DEMO_SCRIPT.md)
- [ ] Shows nothing simulated as if it were live
- [ ] Has captions

## Final check

- [ ] Read the "Do not say" list in the [judge Q&A](../internal/judge-qa.md).
- [ ] Compare the presentation and video with what Round 1 promised. See the [competition strategy](../internal/competition-strategy.md).
