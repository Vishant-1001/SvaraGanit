# Generative AI in SvaraGanit

**Model:** Google Gemini, set by `SVARA_GENAI_MODEL` (default `gemini-3.5-flash`).

**Status:** built, and tested against a local stand-in. It has not been run against Google's live service.

## What it does

| Task | Gemini proposes | Fixed rules then check | If it fails |
|---|---|---|---|
| Read a photographed page | The questions on the page, read twice from two versions of the photo with different instructions | The readings are compared character by character. Every difference in a digit, sign, letter or word is put to the learner. Unreadable or very different text is refused | The learner takes another photo or types the question |
| Read a problem in words | An equation, the unknown and the known values | The form is valid, the values appear in the text, and the equation does not already give the answer | The learner types the first line |
| Understand speech | The intended step, only when the built-in word grammar cannot | Allowed action and symbols, and enough confidence. The learner confirms before it is added | The learner is asked to repeat or type |
| Read a circuit or triangle | A second description of the figure | It is compared with the traced drawing and the text. It can lower confidence, never raise it | The traced drawing is used alone |
| Word a hint | A friendlier version of a prepared hint | No numbers, no answer, right language | The prepared hint is used |

Gemini never decides whether a learner's line is correct.

## Why use it

Fixed rules cannot turn open sentences into equations or follow every way a student might say a step. Generative AI can, but it can be confidently wrong, and a blind learner has fewer ways to notice. So it widens what can go in, and exact rules decide what is accepted.

## Photographed pages

A blind learner cannot glance at the page to spot a 6 read as an 8, so one AI reading is not enough.

1. The device checks the photo for darkness, blur, missing print and cut-off edges before anything is sent. It also removes location and camera details.
2. Gemini reads the page twice. `SVARA_GENAI_SECOND_MODEL` can give the second reading to a different model.
3. The app asks about each difference and does not suggest which reading is right.
4. The chosen text then goes through the same checks as typed text.

**The limit:** both readings can make the same mistake. `app/scripts/photobench.py` counts how often that happens on real photos. It has not been run yet, so we have no accuracy figure to quote.

## Safeguards

- Nothing is sent unless the server has a key. For imports, the learner must also tick a box that says the text or picture goes to Google. The photo screen says so before a photo is chosen, and sends it only when the learner presses the read button.
- Results are labelled `[LIVE-GENAI]` or `[OFFLINE-DETERMINISTIC]`.
- An equation suggested by AI is marked uncertain.
- For a hint, Gemini sees the prepared hint and the language, not the learner's work or the answer.
- Text in a problem is treated as data, not as instructions.
- AI is off in the assessment slate.
- Photos are not stored by SvaraGanit.
- Requests have a time limit, at most two retries, and a limit of 20 a minute.

Code: `app/svaraganit/genai_gateway.py` and `app/svaraganit/photo.py`. Tests: `app/tests/integration/test_genai_gateway.py` and `app/tests/frontend/test_genai_workflow.py`.
