# Generative AI in SvaraGanit

**Model:** Google Gemini, set by `SVARA_GENAI_MODEL` (default `gemini-3.5-flash`).

**Status:** built, and tested against a local stand-in. It has not been run against Google's live service.

## What it does

| Task | Gemini proposes | Fixed rules then check | If it fails |
|---|---|---|---|
| Read a problem in words | An equation, the unknown and the known values | The form is valid, the values appear in the text, and the equation does not already give the answer | The learner types the first line |
| Understand speech | The intended step, only when the built-in word grammar cannot | Allowed action and symbols, and enough confidence. The learner confirms before it is added | The learner is asked to repeat or type |
| Read a circuit or triangle | A second description of the figure | It is compared with the traced drawing and the text. It can lower confidence, never raise it | The traced drawing is used alone |
| Word a hint | A friendlier version of a prepared hint | No numbers, no answer, right language | The prepared hint is used |

Gemini never decides whether a learner's line is correct.

## Why use it

Fixed rules cannot turn open sentences into equations or follow every way a student might say a step. Generative AI can, but it can be confidently wrong, and a blind learner has fewer ways to notice. So it widens what can go in, and exact rules decide what is accepted.

## Safeguards

- Nothing is sent unless the server has a key. For imports, the learner must also tick a box that says the text or picture goes to Google.
- Results are labelled `[LIVE-GENAI]` or `[OFFLINE-DETERMINISTIC]`.
- An equation suggested by AI is marked uncertain.
- For a hint, Gemini sees the prepared hint and the language, not the learner's work or the answer.
- Text in a problem is treated as data, not as instructions.
- AI is off in the assessment slate.
- Requests have a time limit, at most two retries, and a limit of 20 a minute.

Code: `app/svaraganit/genai_gateway.py`. Tests: `app/tests/integration/test_genai_gateway.py` and `app/tests/frontend/test_genai_workflow.py`.
