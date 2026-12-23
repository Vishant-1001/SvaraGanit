# GHCI 27: SvaraGanit v5.0 judge questions

Updated 23 December 2026. Statements about the app come from its tests. Statements about other products and rules come from the team's [source register](../research/SVARAGANIT_SOURCE_REGISTER.csv), collected by 7 December. Check those again before the finale.

## 1. Have you tested this with blind students?

No, not yet. It has not been tested with NVDA or TalkBack either. We have 245 automated tests, including keyboard-only use, automated accessibility checks in three colour themes, and 320-pixel layout. Those find faults, but they cannot show that a blind student finds it usable. That is our next step.

*Update this answer as soon as any testing has happened.*

## 2. Where is generative AI essential?

It handles what fixed rules cannot:

- turning an open sentence into an equation
- interpreting a spoken phrase our word grammar does not recognise
- giving a second reading of a figure
- rewording a hint

Gemini only proposes. Fixed rules check every reply, and AI can lower our confidence in a figure but never raise it. Everything AI produces is labelled.

**Be ready for the follow-up:** "Have you run it with Gemini?" Unless you have by then, the honest answer is: "The integration is built and tested against a stand-in, not yet against Google's service."

## 3. Isn't this just an algebra checker with AI added?

The checking is deliberately not AI, because a learner must be able to trust it. AI widens what the learner can bring in and how they can say it. Without AI they can still practise offline. With it, they are not limited to problems someone has already prepared.

## 4. MathCAT and MathVoice exist. What is new?

By our research, MathCAT reads maths aloud but had no Indian-language speech, and MathVoice edits single formulas by voice in English. SvaraGanit is about multi-step working in Hindi, Tamil and English: checking each line, naming the mistake, handling tables and circuits, and working offline. We use standard MathML, so it is meant to work alongside tools like MathCAT.

## 5. What about services that make PDFs accessible, such as I-Stem?

They make a question readable. We help with what comes next, which is working it out. The two fit together.

## 6. What if the AI or the app misreads a diagram?

There are three outcomes: clear and matching the text, uncertain, or refused. An uncertain figure cannot be used until the learner chooses a reading or says a teacher checked it, and that choice is recorded.

In our 8 benchmark figures and tables, none of the unsafe ones was accepted as clear. That is a small set we wrote ourselves, using clean drawings. We have not measured scans or phone photos, and the app does not read labels inside pictures.

## 7. Exams ban AI. Does this help on exam day?

The assessment slate turns off hints, checks, AI and voice, and works offline. It was designed with the XRCVC procedure on assistive technology in mind. No exam body has approved it. It also locks only our app, so it cannot stop someone opening another one. We call it a practice slate.

## 8. Can a student fake the record?

The record shows whether it was changed after it was written. It does not prove who did the work, and someone could rebuild a whole record before it was ever saved. We do not claim otherwise.

## 9. Does voice work in a noisy classroom?

No step needs voice. Everything can be done with large buttons or the keyboard. We have tested the voice flow with a simulated recogniser, not with real speakers or noise. Browser speech recognition may also send audio to the browser's maker, and the app tells the learner so.

## 10. Did you test on real course material in an Indian language?

The bundled Hindi and Tamil problems are original. We wrote them at Class 9 and 10 level. They are **not** copied from NCERT or SCERT books. Learners can add their own problems.

*The contest brief asks for real course material, so close this gap before Round 2 if you can.*

## 11. What is your measurable before and after?

| Measure | Before | After |
|---|---|---|
| Syllables to hear after each step, average | 12.2 for the whole line | 9.7 for the change only |
| Worked steps announced in 16 syllables or fewer | 29 of 34 in our first full build | 34 of 34 |
| Unsafe figures accepted | 2 of 3 by counting loops | 0 of 3 |
| Answer-revealing hints caught | 1 of 8 by exact match | 8 of 8 |

These measure the software on our own examples. They are not evidence of better learning.

## 12. Who pays?

Learners use it free. The app needs no AI or cloud service for practice, so a learner's running cost is close to nothing. Our plan is to charge test-preparation companies and university support units. Prices and margins are estimates in our [business model](SVARAGANIT_BUSINESS_MODEL_AND_UNIT_ECONOMICS_V4.md). We have no customers and have not tested the prices.

## 13. Can it scale?

Most work happens on the learner's device, which helps. The server is a single process with one database file, suitable for a classroom. A public service would need HTTPS hosting, access control, request limits and a larger database. None of that is built.

## Do not say

| Avoid | Reason |
|---|---|
| "Certified" or "secure" exam | No approval, and it locks only this app |
| "74.84% fewer syllables" or "more than 50%" | From the old benchmark; the current average saving is about 20% |
| "0% false acceptance" or "0% leakage" | True only of a few examples we wrote |
| "Tested on NCERT, SCERT or IBPS items" | The problems are original |
| "Works with TalkBack and NVDA" | Not tested |
| "18/18 tests" | An earlier build. It is now 245 |
