# SvaraGanit: architecture

The learner's device does the maths. The server delivers the app, passes photos to Gemini, carries work between teacher and student, and can keep a copy of the work.

```mermaid
flowchart LR
  P[Photo] --> Q[Quality check on the device]
  Q -. online .-> G[Gemini reads 2 or 3 times]
  G --> D[Learner settles each difference]
  T[Typed question] --> R
  D --> R[Fixed rules: find the equation, check it can be finished]
  R --> W[Workspace on the device]
  W --> K[kernel.js checks every line]
  K --> W
  W --> DB[(IndexedDB)]
  W -- student sends --> B[Class on the server, checked again]
  B -- comments --> W
  B <--> H[Teacher's page]
  DB -. only if turned on .-> S[(SQLite on the server)]
```

## Parts

| Part | Job |
|---|---|
| `static/js/kernel.js` | Parse, check, describe and hint, in the browser |
| `static/js/workspace.js` | The solving screen |
| `static/js/photo.js` | Photo check and settling differences |
| `static/js/classroom.js`, `handin.js` | Teacher's screens; sending work and hearing comments |
| `static/js/balance.js` | Turns the difference between two sides into notes |
| `static/js/reaction.js`, `chem.js` | Chemical equations: the screen and the rules |
| `static/js/screens.js` | Other screens |
| `static/js/store.js`, `static/sw.js` | Work saved on the device; offline start |
| `svaraganit/verification.py`, `ast_engine.py` | The same maths in Python: the reference, and the check when work is saved |
| `svaraganit/classroom.py`, `chemistry.py` | Checks handed-in work again; the chemistry rules in Python |
| `svaraganit/photo.py` | Compares the readings |
| `svaraganit/genai_gateway.py` | Every Gemini request, and the checks on its replies |
| `svaraganit/api.py` | Web address handling, request limits and the switch for removed features |

Two engines exist so that checking works offline without a large download. A test compares them on hundreds of inputs.

## What AI may do

| Task | Gemini proposes | Who decides |
|---|---|---|
| Read a photo | Two readings, and a third if they differ | The learner settles differences; fixed rules find the equation |
| Turn a sentence into an equation | One equation | Fixed rules check it, then the learner accepts it |
| Understand an unusual spoken step | The intended step | The learner confirms it |
| Reword a hint | Friendlier words | A filter rejects numbers and answers |

Gemini never judges a line. See [Generative AI](genai.md).

## Checking a line

1. A small grammar reads the text. Nothing is run as code.
2. Exact fractions decide whether the new line has the same solution as the last correct one. Values that would divide by zero are excluded.
3. If not, rules look for a known mistake, such as a sign not changed. If none fits, the app says only that the line does not follow.
4. A wrong line stays in the list, and work continues from the last correct one.

Before work starts, the same algebra refuses questions with two unknowns, a non-linear equation, or no single answer.

## Teacher and student

1. The question is checked when the teacher sends it, so a student never receives one that cannot be finished.
2. Nothing reaches the teacher until the student chooses to send it.
3. The server works out every verdict again from the lines. It does not trust the student's device.
4. Lines already sent cannot be changed, only added to. That keeps comments on the right line.

A "possible typing slip" is a wrong line that would follow if one key were different: a neighbouring digit, two digits swapped, a digit missed or doubled, or plus for minus. A real maths mistake can look the same, so the wording says "possible".

## The balance

Both sides are worked out with the value that solves the original question. That value is never shown. Left plays first, then right, then both together, so it also works on one speaker or with hearing in one ear. The words follow after the sound, so the two do not overlap. Chemical equations use the same sound for each element.

## Speech and screen readers

- One polite live region announces each result, by default through the learner's screen reader.
- After a line is added, the app normally speaks only what changed. `Alt+8` speaks the whole current line and `Alt+0` repeats the last message.
- Equations appear either as spoken text or as MathML, never both. The learner chooses.
- The page order is question, current line, actions, all lines.

## Storage and privacy

- Profiles, problems and work are kept in the browser. Saving to the server is off until the learner turns it on.
- The server stores a hash of the profile's random token. Erasing a profile removes both copies, and any questions, answers and comments that belong to it.
- A photo is redrawn on the device, which removes location data, and is sent only when the learner presses the button. SvaraGanit does not keep it.

See [security and responsible AI](security-and-responsible-ai.md).

## Offline

A service worker stores the whole app, about 400 KiB before compression. Reading photos and AI help need a connection. Offline start needs `localhost` or HTTPS.

## Limits

- One server process and one database file suit a pilot, not a national service.
- Requests are limited to 6 MiB, and AI requests to 20 a minute for the whole server.
- Code for removed features remains on the server and still has to be maintained. It answers "not in product" unless `SVARA_LAB=1` is set.
