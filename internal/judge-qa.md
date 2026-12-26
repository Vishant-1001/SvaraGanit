# SvaraGanit: judge questions

Updated 26 December 2026. Longer answers are in the [audit](SVARAGANIT_BRUTAL_AUDIT.md).

| Question | Answer |
|---|---|
| Have blind students used it? | Not yet, and not with NVDA or TalkBack either. We have 383 automated tests, which find faults but do not show that it is usable. *Update this as soon as anything has happened* |
| Where is GenAI essential? | Reading the printed page. Fixed rules cannot do that. AI can also turn a sentence into an equation. It never judges a line |
| Have you run live Gemini? | *Only say yes if you have.* Otherwise: it is built and tested with a stand-in, not with Google's service |
| What if both readings make the same mistake? | We do not catch it. The app tells the learner that. Our tool for measuring how often is ready but has not been run on real photos |
| Isn't comparing AI answers already known? | Yes. A 2025 study with 15 blind and low-vision people found that it helped them spot unreliable claims. We apply it to the exact digit or sign in a maths question |
| Why not use MathCAT or Mathpix? | MathCAT reads maths aloud but has no Hindi or Tamil. Mathpix turns print into maths. We found neither checking a learner's working. We have not compared them side by side |
| What does the teacher need? | A browser. No account and no Braille. Real use on separate devices needs hosting with HTTPS, which we have not set up |
| Can a student cheat? | Yes, as with any homework. The teacher sees every line and every undone line, but the app cannot prove who typed them |
| Is the sound balance new? | We found touch versions and sound for graphs, but no sound balance for equations. Our search was limited. We have not tested whether learners find it clear |
| Why chemistry? | It is the same idea: two sides that must match. Atoms are counted by fixed rules, not AI |
| Why only linear equations? | It does one task from start to finish and refuses the rest honestly. Learners should decide what comes next |
| What happened to tables, circuits, Braille and the exam slate from Round 1? | We removed them. They served different users, were tested only on clean drawings, or needed approval or expert review we do not have |
| Can the checking be wrong? | In 2,800 random steps, judged by separate arithmetic, neither engine gave a wrong verdict. That covers linear equations only |
| Does it work offline? | Yes, tested with the server stopped. Photos and AI help need a connection |
| Does it improve learning? | We do not know. A five-person study is designed but has not been run |
| Is the content from NCERT? | No. We wrote all 18 problems |
| Who pays? | Probably a special school, an NGO programme or a state inclusive-education office, after a free pilot. We have not spoken with any |
| Can it scale? | Solving runs on the device. Public hosting would need HTTPS, access control and a larger database |

## Do not say

| Avoid | Reason |
|---|---|
| "The first" or "the only" | Our search was limited |
| "Works with NVDA and TalkBack" | Not tested |
| "Catches every misread digit" | Shared mistakes pass unnoticed |
| "50% fewer syllables", or "20%" | For the current problems the saving is about 8% |
| "Tested on NCERT, SCERT or IBPS" | The problems are original |
| Any circuit, table, Braille or exam feature | No longer in the product |
