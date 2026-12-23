# SvaraGanit v5.0: technical architecture

## Overview

The browser does all learner work itself. The server is needed for the first visit, for turning files into problems, for optional AI help and for optional saving.

```mermaid
flowchart LR
  L[Learner] --> UI[Web app]
  UI --> K[kernel.js: parse, check, speak, Braille, record]
  UI --> DB[(IndexedDB on the device)]
  SW[Service worker] --> UI
  UI -. when online .-> API[FastAPI server]
  API --> E[Python engine: SymPy, NumPy]
  API --> S[(SQLite)]
  API -. only with a key .-> G[Gemini]
  G -. proposal .-> E
```

## Main decisions

| Decision | Reason | Cost |
|---|---|---|
| Two engines, Python and JavaScript | Learners need checking offline without a large download | Every change must be made twice; the parity test catches differences |
| Exact fractions, never floating point | A line must not be judged by rounding | Algebra is limited to supported forms |
| One canonical expression tree (SvaraAST) | Speech, Braille, MathML and checking all describe the same structure | |
| AI proposes, fixed rules decide | A model can be wrong with confidence | Some valid AI proposals are rejected |
| No build step or framework | The whole app is about 360 KiB uncompressed | More hand-written code |

## Checking a line

1. The text is parsed by a small whitelist grammar. Nothing is evaluated as code.
2. The new line is accepted if it has exactly the same solutions as the current line once known values are filled in, or if it restates a relation given in the problem.
3. Otherwise eight rules look for a known mistake, such as adding parallel resistors as if they were in series.
4. If no rule fits, the app says only that the line does not follow.

A line that does not follow stays in the record, but the next line is compared with the last line that did.

## Figures

The picture is reduced to strokes, the strokes to a graph, and the graph is compared with the problem text.

| Tier | Meaning | What the learner can do |
|---|---|---|
| 1 | The complete labelled graph is clear and agrees with the text | Use the figure |
| 2 | More than one reading is possible, or figure and text disagree | Hear the possible readings and choose one first |
| 3 | The figure cannot be read safely | Work from the text only |

AI can lower a tier but never raise it. Counting loops, the v5.0 method, is not enough: it accepts two of the three unsafe benchmark figures.

## Records

Each line stores a SHA-256 code over the session, problem, mode, position, text, time and the previous code. Changing any line breaks every code after it. Undo adds a "withdrawn" entry rather than deleting. The server recomputes every code and verdict when a device saves, and only appends.

The browser saves a line in a single transaction that also checks the stored line count, so two open tabs cannot overwrite each other.

## Storage

- **Device:** profiles, sessions and imported problems in IndexedDB.
- **Server:** SQLite with numbered migrations (now version 2). It stores a hash of the profile's random token, not the token itself.

Saving to the server is off until the learner turns it on.

## Speaking

By default the app writes to one polite live region and leaves speaking to the learner's screen reader. Self-voicing is optional and turns the live region off, so nothing is spoken twice. Either the spoken tree or the raw MathML is exposed, never both.

## Limits

Equations are limited to 256 characters, 160 tree nodes and exponents up to 10. Tables are limited to 60 rows by 24 columns, and requests to 6 MiB. The server uses one process and one SQLite file, which suits a classroom rather than a large public service.
