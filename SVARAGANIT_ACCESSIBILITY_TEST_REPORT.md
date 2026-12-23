# SvaraGanit v5.0: accessibility test report

**No screen reader has been used with this version.** NVDA and TalkBack were not available where it was built, and no blind or low-vision person has tried it. The results below come from automated browser tests in Microsoft Edge on 23 December 2026. They find many faults but cannot show that the app is usable.

## Results

| Check | Result |
|---|---|
| axe-core on every screen: light in English, yellow on black in Hindi, white on black in Tamil | No violations |
| 320 px width (the same as 400% zoom at 1280 px), including Hindi at 1.6 times text size | No sideways page scrolling |
| Size of every button, link and field | At least 44 by 44 px |
| Hindi algebra problem by keyboard only | Completed |
| Focus moves to the heading on a new page, and every stop has a visible outline | Pass |
| One polite live region; adding a line makes one announcement | Pass |
| Screen-reader mode never uses the browser's own voice | Pass |
| Self-voicing turns the live region off | Pass |
| Either the spoken tree or raw MathML is exposed, never both | Pass |
| Errors keep the typed text, explain the problem and return focus to the field | Pass |
| Language of the page changes with the interface | Pass |

Tests: `tests/frontend/test_accessibility.py` and `tests/frontend/test_app.py`.

## Known gaps

- All 34 worked-example steps are announced in 16 syllables or fewer in the language of the problem. With the app set to Tamil, three steps of problems written in Hindi or English still take 17, 20 and 25.
- The short wording, such as "R 1 is 4, R 2 is 12", needs review by learners and fluent Hindi and Tamil speakers.
- `Alt` with a number may clash with a screen reader, browser or keyboard layout. Every action also has a button.
- Self-voicing depends on Hindi and Tamil voices being installed on the device.
- Braille output has not been read by a Braille user or transcriber.

## Checks a person still needs to make

Use NVDA with Edge or Chrome on Windows, and TalkBack with Chrome on Android. For each one:

1. Complete set-up without sighted help.
2. Solve a Hindi algebra problem. Is each change announced once, and in the right language?
3. Explore the group-loans table. Is the full heading path clear, or too long?
4. Work through the unclear circuit. Is it obvious that a choice is needed?
5. Switch to raw MathML and back. Is anything read twice?
6. Complete an assessment, then find the review page.
7. Record time taken, errors, and anything the person had to ask about.

The self-report at `/api/v5/acr` follows the headings of IS 17802. It is not a certificate.
