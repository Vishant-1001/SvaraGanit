# SvaraGanit: accessibility test report

**No screen reader and no blind or low-vision person has been used to test this version.** The results are automated, from Microsoft Edge on 26 December 2026. They find faults but cannot show that the app is usable.

## Approach

The screen reader is the main way in, not an extra. Every action works by keyboard, and nothing needs sight, a mouse or a voice. The team worked towards WCAG 2.2 AA. This is not a conformance claim.

## Automated results

| Area | Check | Result |
|---|---|---|
| Standards | axe-core on every screen, in three themes and three languages | No violations |
| Keyboard | Hindi and Tamil problems solved without a mouse | Pass |
| Keyboard | Focus moves to the heading on a new page, and every stop is visible | Pass |
| Screen-reader behaviour | One live region; one announcement for each added line | Pass |
| Screen-reader behaviour | Equations exposed as spoken text or MathML, never both | Pass |
| Screen-reader behaviour | The app's own voice stays silent in screen-reader mode | Pass |
| Maths navigation | Question, current line, actions, then all lines, in reading order | Pass |
| Maths navigation | `Alt+8` speaks the current line without losing typed text or focus | Pass |
| Sound | The balance is also given in words after the sound, and can be switched off | Pass |
| Sound | The heavier side is the lower note, in its own ear | Pass |
| Teacher's screens | axe-core on sending, reading and commenting | No violations |
| Language | Page language follows the interface; each problem carries its own language | Pass |
| Errors | Typed text is kept, the problem is explained and focus returns to the field | Pass |
| Low vision | 320 px width, equal to 400% zoom, and 1.6 times text in Hindi | No sideways scrolling |
| Touch | Buttons, links and fields | At least 44 by 44 px |

## Fixed in this round

- The current line was far from the actions, so a learner had to go back to hear it.
- "Put in known values" appeared when there were no known values.
- A button was labelled "Inspect Raw MathML". It now says "Let my screen reader read the maths itself".
- A photo judged empty gave no way to continue.

## Known problems

- `Alt` with a number may clash with a screen reader, browser or keyboard layout. Every action also has a button.
- We do not know whether learners will find the balance sounds clear. They need trying with people, including people with some hearing loss.
- `Alt` shortcuts do not help on a phone without a keyboard.
- Taking a photo squarely is itself hard without sight. The app checks the picture afterwards but does not guide the camera.
- If the learner cannot settle a difference between readings, they need a closer photo or another person.
- NVDA has no Hindi or Tamil maths speech, so letting it read MathML will probably work well only in English.
- Hindi and Tamil wording has not been reviewed.

## Manual tests still to do

Use NVDA with Edge on Windows, and TalkBack with Chrome on Android:

1. Set the app up without sighted help.
2. Solve `5x − 2 = 3x + 8` in Hindi. Is each result heard once, in the right language?
3. Make a mistake and recover.
4. Photograph a printed question and settle a difference.
5. Open the balance with `Alt+9`. Do the notes and the screen reader overlap? Can the learner tell level from tipped without the words?
6. Open a teacher's link, send the work and find the comment.
7. Turn on MathML reading, then turn it off.

## A small learner study

Five blind students who already use a screen reader, with consent (and a guardian's for minors).

1. Each solves one question their usual way and one in SvaraGanit. Half start with SvaraGanit.
2. Record whether they finished without help, the time, the number of corrections and each request for help.
3. Ask what they would stop using, and what they would miss.
4. Report every result, with the number of people. Five people can reveal problems but cannot prove a benefit.
