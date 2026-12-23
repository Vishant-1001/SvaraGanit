# Tools, models and data

## Data sources

| Data | Source |
|---|---|
| 10 bundled problems, with worked examples and transfer tasks | Written for this project. **Not** taken from NCERT, SCERT or exam papers, although some file names contain those words |
| 24 benchmark items and 8 hint probes | Written for this project |
| Hindi, Tamil and English wording | Written for this project. Not reviewed by professional translators |
| Braille rules | Based on published Nemeth and Bharati codes, compared with liblouis and Speech Rule Engine |
| Learner's own problems | Added by the learner. Learners must have the right to use what they add |

No model was trained, and no learner data was collected.

## How a problem is processed

1. The learner gives text, a table, a figure, a web page or a `.svara` file.
2. Fixed rules find equations, known values and table headings. A figure is traced into a graph.
3. If the learner asked for AI help, Gemini proposes and the rules check it.
4. Text and figure are compared. The result is clear, uncertain or refused.
5. The problem is stored on the learner's device. Saving sessions to the server is a separate choice.

## Model

| Model | Use | Terms |
|---|---|---|
| Google Gemini, through its API | Optional; see [Generative AI](genai.md) | Google's API terms. Needs the team's own key and may cost money |

## Software

Licences are as declared by each installed package.

| Package | Licence |
|---|---|
| FastAPI, Pydantic, pydantic_core, AnyIO, h11, annotated-doc, annotated-types, typing-inspection | MIT |
| Uvicorn, Starlette, Click, idna, colorama, SymPy, mpmath | BSD |
| NumPy | BSD-3-Clause, with parts under 0BSD, MIT, Zlib and CC0 |
| Pillow | MIT-CMU |
| OpenTelemetry API | Apache-2.0 |
| typing_extensions | PSF-2.0 |
| *Tests only:* pytest, pluggy, iniconfig | MIT |
| *Tests only:* Playwright | Apache-2.0 |
| *Tests only:* HTTPX, httpcore, Pygments | BSD |
| *Tests only:* packaging | Apache-2.0 or BSD-2-Clause |
| *Tests only:* greenlet | MIT and PSF-2.0 |
| *Tests only:* certifi, axe-core (copy included in `app/tests/frontend/vendor`) | MPL-2.0 |

Python itself and SQLite are also used. The web app uses no outside JavaScript libraries.

## Development tools

To be completed by the team before submission. Include editors, design tools and any AI assistants, because the contest asks for the tools used.

## Licence of this project

None has been chosen, so others have no general permission to reuse the code.
