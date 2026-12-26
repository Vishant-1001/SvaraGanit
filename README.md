# SvaraGanit (स्वरगणित)

**Same question. Same class. Nobody in between.** A teacher sends a question. A blind student solves it by ear, line by line, in Hindi, Tamil or English. The teacher reads the working as ordinary written maths and comments on the exact line.

GHCI 27 Hackathon, Problem Statement 2: Accessible Learning

Today a blind student's maths often passes through a helper: someone to read the question, and someone to turn the working into print. SvaraGanit removes that step. It checks each line and never hands over the answer.

**For:** blind and low-vision students who use a screen reader and are learning to solve equations, and their teachers.

## Try it

You need Windows, Python 3.12, and Edge or Chrome.

```powershell
powershell -ExecutionPolicy Bypass -File app\scripts\start.ps1
```

Open <http://localhost:8000>, complete the short set-up, and choose **Problems** or **Type a question**. During work, `Alt+5` types a line, `Alt+7` gives a hint, `Alt+8` reads the current line, `Alt+9` plays the balance and `Alt+0` repeats the last message.

### Try the teacher and the student on one computer

1. In Edge, open **Class**, then **For teachers**. Type `Solve 2x + 3 = 11` and create a code.
2. In an InPrivate window, open the link and solve it as the student. Choose **Send to my teacher**.
3. Back in the first window, read the answer and comment on a line.

Two separate devices need the app on a server with HTTPS. See the [deployment guide](docs/deployment.md).

### Turn on photo reading

Photo reading needs your own Gemini key. Google may charge for use. Set the key in the same window before starting the app, and never put it in a file in this repository. Nothing is sent to Google without a key.

| Setting | Default | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | none | Turns on photo reading and optional AI help |
| `SVARA_GENAI_MODEL` | `gemini-3.5-flash` | Model |
| `SVARA_GENAI_SECOND_MODEL` | same model | A different model for the second reading |

Other settings are in the [deployment guide](docs/deployment.md).

## What it does

- **Joins teacher and student.** A code or link carries the question. Working comes back with every line, including undone ones, and comments return to the line they are about
- **Points out possible typing slips** before the work is sent, without saying which key
- **Plays the balance.** Take 3 from one side of `2x + 3 = 11` and the sound tips. Take it from the other and it settles. The same result is always given in words
- **Balances chemical equations** the same way, by counting atoms with fixed rules
- **Reads a printed question.** Gemini reads the page twice, and a third time if the readings differ. The student settles each difference
- **Refuses early** when it cannot finish a question, and says why
- **Checks every line** with exact algebra, not AI, and says where to look for common mistakes
- **Says what changed** after each line instead of repeating everything
- **Offers practice:** 18 problems, covering six skills in each language, each with a new problem to try without help
- **Saves a page** that a sighted teacher can open in any browser
- **Works offline** after the first visit, except for photos and AI help

## What it does not do

- Name chemicals, predict what a reaction makes, or handle ions and charges
- Pairs of equations, quadratics, inequalities, factorising, trigonometry, geometry, graphs or tables
- Read handwriting reliably: this has not been tested
- Produce Braille files, or run approved examinations
- Guide the camera while the photo is being taken

## What has been tested

383 automated tests pass. They include a teacher and a student in two browsers, a full session with the server stopped, and 2,800 random steps judged by separate arithmetic.

**Not tested:** real teachers, a class on separate devices, blind or low-vision learners, NVDA, TalkBack, Android phones, real photos and live Gemini. Fluent speakers have not reviewed the Hindi and Tamil. The accuracy of photo reading is unknown, and both readings can make the same mistake.

```powershell
powershell -ExecutionPolicy Bypass -File app\scripts\test.ps1
```

Tests also need Node 20 or later and Edge.

## How it works

```mermaid
flowchart LR
  P[Photo of a page] -. online .-> G[Gemini reads it 2 or 3 times]
  G --> D[Student settles differences]
  T[Typed question] --> R[Fixed rules]
  D --> R
  R --> W[Workspace on the device]
  W --> C[Exact checking]
  C --> W
  W <--> H[Teacher: reads every line, comments]
```

Built with Python, FastAPI, SymPy, SQLite, and plain HTML, CSS and JavaScript.

## Round 2 topics

| Topic | Where to read |
|---|---|
| Solution overview and key features | [Product strategy](docs/SVARAGANIT_FINAL_PRODUCT_STRATEGY.md) |
| Technology and architecture | [Architecture](docs/SVARAGANIT_FINAL_ARCHITECTURE.md), [API](docs/api.md) |
| GenAI models and components | [Generative AI](docs/genai.md) |
| Data sources and processing | [Tools and data](docs/tools-and-data.md) |
| Security, privacy and responsible AI | [Security and responsible AI](docs/security-and-responsible-ai.md) |
| Scalability and real-world use | [Scalability](docs/scalability.md), [deployment](docs/deployment.md) |
| Evidence | [Evaluation](docs/SVARAGANIT_EVALUATION_REPORT.md), [accessibility](docs/SVARAGANIT_ACCESSIBILITY_TEST_REPORT.md), [research](docs/SVARAGANIT_RESEARCH_DOSSIER.md) |
| Demo | [Demo script](submission/SVARAGANIT_DEMO_SCRIPT.md) |

## Folders

| Folder | Contents |
|---|---|
| [`app/`](app/README.md) | Source code, tests and benchmark |
| `docs/` | Documents above, and the [changelog](docs/changelog.md) |
| [`submission/`](submission/README.md) | Round 2 checklist and demo script |
| `internal/` | Team planning notes |
| `research/`, `archive/` | Earlier plans, code and reports. They do not describe the current app |
