# SvaraGanit (स्वरगणित)

**A place for blind and low-vision students to work out maths line by line, by ear, in Hindi, Tamil and English.**

GHCI 27 Hackathon, Problem Statement 2: Accessible Learning

An accessible PDF can make a maths question readable. It does not give a blind student anywhere to work it out. With SvaraGanit the student photographs a printed question, hears it read back, and is asked about any part the AI was unsure of. Then the student explores an equation, table or circuit part by part, writes the next line by keyboard, touch or voice, and hears what changed and whether it follows. If a line is wrong, the app helps find the mistake without giving the answer. After the first visit it works with no internet connection.

## Try it

You need Windows, Python 3.12, and Edge or Chrome.

```powershell
powershell -ExecutionPolicy Bypass -File app\scripts\start.ps1
```

Open <http://localhost:8000>, complete the short set-up, then choose **Problems**. The [live demo guide](submission/live-demo-guide.md) gives a seven-minute tour.

## Round 2 topics

| Topic | Where to read |
|---|---|
| Solution overview and key features | This page, and the [feature status](docs/status.md) |
| Technology stack and system architecture | [Architecture](docs/architecture.md), [API](docs/api.md) |
| GenAI models and components | [Generative AI](docs/genai.md) |
| Data sources and processing | [Tools and data](docs/tools-and-data.md) |
| Security, privacy and responsible AI | [Security and responsible AI](docs/security-and-responsible-ai.md) |
| Scalability and real-world use | [Scalability](docs/scalability.md), [deployment](docs/deployment.md) |

## Key features

- **Photograph a question.** Gemini reads the page twice. Where the two readings differ, the student is told and chooses
- **Step-by-step working** with exact checking and eight recognised mistakes
- **Short announcements** that say what changed, not the whole line again
- **Tables** where every number is read with its headings
- **Circuit and triangle figures** that are marked clear, uncertain or refused, never silently guessed
- **Optional Gemini help** for turning sentences into equations, understanding speech, reading figures and rewording hints, with every reply checked by fixed rules
- **Practice assessment slate** with hints, checks, AI and voice turned off
- **Files to take away:** a page for a sighted teacher, and Nemeth and Bharati Braille

## How it works

```mermaid
flowchart LR
  P[Photo of a page] -. needs internet .-> T[Gemini reads it twice]
  T --> D[Student settles any difference]
  D --> R[Fixed rules]
  Q[Sentence, table or figure] --> R
  Q -. optional .-> G[Gemini proposes]
  G --> R
  R --> W[Learner's workspace, on the device]
  W --> C[Exact step checking]
  C --> W
  W --> X[Teacher page, Braille, record]
```

**Built with:** Python, FastAPI, SymPy, NumPy, SQLite, and plain HTML, CSS and JavaScript.

## What has been tested

288 automated tests pass, including a full session with the server stopped. All 24 benchmark items pass, though the team wrote those items itself. See the [accessibility](docs/accessibility.md), [offline](docs/offline.md) and [benchmark](docs/benchmark.md) reports.

**Not tested yet:** blind or low-vision learners, NVDA, TalkBack, Android phones, and Google's live Gemini service. The Gemini integration, including photo reading, has been tested only against a local stand-in, so its accuracy on real pages is unknown.

## Folders

| Folder | Contents |
|---|---|
| [`app/`](app/README.md) | Source code, tests and benchmark |
| `docs/` | Documents for each topic above, and the [changelog](docs/changelog.md) |
| [`submission/`](submission/README.md) | Round 2 presentation, video and checklist |
| `internal/` | Team planning notes |
| `research/` | Earlier research and design documents. They describe plans, not the current app |
| `archive/` | Earlier code and results |
