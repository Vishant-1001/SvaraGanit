# Tools, models and data

## Data sources

| Data | Source |
|---|---|
| 18 practice problems, with worked examples and new problems to try alone | Written for this project. **Not** taken from NCERT, SCERT or exam papers, although some problem codes contain those words |
| 24 benchmark items (8 of them for removed features) and 8 hint probes | Written for this project |
| Hindi, Tamil and English wording | Written for this project. Not reviewed by professional translators |
| Learner's own problems | Added by the learner. Learners must have the right to use what they add |

No model was trained, and no learner data was collected.

## How a problem is processed

1. The learner types a question or photographs one.
2. A photo is checked on the device, then Gemini reads it two or three times. The learner settles any difference.
3. Fixed rules find the equation. If the question is only in words, the learner can ask AI to propose one.
4. The app checks that the equation has one unknown and one answer. If not, it refuses and says why.
5. The problem is stored on the learner's device. Saving work to the server is a separate choice.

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
| NumPy (removed figure features only) | BSD-3-Clause, with parts under 0BSD, MIT, Zlib and CC0 |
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
