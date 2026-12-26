# SvaraGanit: demo script

About 4 minutes. The rules require 3 to 5 minutes, MP4, 100 MB at most. The announcements in scenes 2 to 4 are from automated runs of the app on 26 December 2026.

**The line to remember:** "Same question. Same class. Nobody in between."

## Before recording

1. Start the app.
   ```powershell
   powershell -ExecutionPolicy Bypass -File C:\Users\hehe\SvaraGanit\app\scripts\start.ps1
   ```
2. Open <http://localhost:8000> twice in Edge: a normal window for the **teacher** and an InPrivate window for the **student**. Set up both in English, the student as Asha with "use my screen reader". Place them side by side.
3. Record the computer's own sound in **stereo**, and ask viewers to use headphones. Check that left and right are not swapped.
4. Rehearse with NVDA. It has not been tested. If it misbehaves, record without it and let viewers read the announcement bar. Never present a synthetic voice as a screen reader.
5. For the optional photo scene only, set `GEMINI_API_KEY` yourself before starting the app. Google may charge for use.

## 1. The problem (0:00 to 0:30)

> "A teacher writes one question on the board. Thirty-nine students copy it. The fortieth is blind. She waits for someone to read it to her, and later for someone to turn her working into print. Between her and her teacher, there is always another person."

## 2. The teacher sends it (0:30 to 0:55)

Teacher's window: **Class**, **For teachers**. Type `Solve 2x + 3 = 11`, choose **Create a code**, copy the link and open it in the student's window.

> "The teacher needs no Braille and no special software. One question, one link."

## 3. She hears the balance (0:55 to 2:15)

Student's window: choose **Start**, then:

| Do | Hear |
|---|---|
| `Alt+9` | Two equal notes. "Level. Left side: 2 times x, plus 3. Right side: 11." |
| Take away `3`, left side only, Enter | The notes split. "Tipped. The right side is heavier." |
| Take away `3`, right side only, Enter | Equal again. "Level. Left side: 2 times x. Right side: 8. You can write this as your next line." |
| **Write this as my next line**, Enter | Line 1 follows |
| `Alt+5`, type `x = 5`, Enter twice | Line 2 does not follow |

Stay silent while the notes play.

> "Every sighted child is shown a picture of a balance. She hears one. Take from one side and it tips. Do the same to the other and it settles."

## 4. She sends it, and the teacher answers (2:15 to 3:10)

1. Choose **Send to my teacher**. The app says: "Line 2 does not follow, but it is one key away from a line that does."
2. Go back, undo, type `x = 4`, and send.
3. Teacher's window: **Read answers**. Show ordinary written maths, with the undone line crossed out. Comment on line 1: "Good, you kept it level."
4. Student's window: open **My work**. The app says there is a comment. Choose **Go to line 1** and hear it there.

> "Before she sends it, the app warns her about a possible slip. It does not tell her the answer. Her teacher reads every line, even the one she undid. And the comment comes back to the exact line."

## 5. The same balance, another subject (3:10 to 3:40)

Student's window: **Problems**, **Balance a chemical equation**, `H2 + O2 → H2O`. Set water to 2: "H: 2 left, 4 right." Set hydrogen to 2: "Balanced. Every element matches."

> "Now it is chemistry. The same balance. Atoms are counted by fixed rules, not by AI."

## 6. Close (3:40 to 4:00)

> "Hindi, Tamil and English. Solving works without internet. No blind learner has tried it yet. That is our next step, and it is the one that counts. SvaraGanit. Same question. Same class. Nobody in between."

If learners or teachers have tried it by then, say what actually happened and how many there were.

## Optional: from a printed page (30 to 40 seconds)

The contest expects GenAI to be a core part, so include this if **live Gemini works**. Shorten scenes 3 and 5 to fit. Never show the test stand-in as Gemini.

1. Choose **Photograph a question** and pick a photo of a printed equation.
2. If the readings differ, settle it aloud. If they agree, say so. Do not stage a difference.

> "When the question is on paper, Gemini reads the page twice. If the readings differ, the app tells her where the doubt is. It never picks for her."

## Say this, not that

| Say | Not |
|---|---|
| The teacher reads it directly, in a browser | Works in schools today |
| Shown here in two windows on one computer | Anything that suggests two devices, unless you used two |
| Built for screen readers; testing is next | Works with NVDA and TalkBack |
| Possible typing slip | Finds typing mistakes |
| One equation at a time | Solves maths and chemistry |
| We found no other sound balance for equations | The first or only |

## If something fails

- **No sound:** check that **Play sounds** is ticked. The words still give the result.
- **Link says "no question has this code":** the server was restarted with a different database. Create a new code.
- **Start again:** Settings, then erase the profile. This cannot be undone, and it deletes that person's questions or answers.
