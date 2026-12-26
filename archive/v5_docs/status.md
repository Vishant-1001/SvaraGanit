# SvaraGanit v5.0: implementation status

Checked on 23 December 2026 on Windows 11 with Python 3.12.10 and Microsoft Edge. All 288 automated tests pass, and so do all 24 benchmark items.

"Tested" below means tested by automated software. No blind or low-vision learner, teacher, translator or Braille transcriber has reviewed this version.

## Features

| Feature | Status | Evidence | Tests | Outstanding |
|---|---|---|---|---|
| Algebra workspace: explore, write, preview, undo | Implemented and tested | Hindi and Tamil journeys completed in a browser, Hindi by keyboard only | `tests/frontend/test_app.py` | Learner trials |
| Step checking and eight mistake rules | Implemented and tested | Benchmark steps 8/8 | `tests/unit/test_verification.py` | Only the supported kinds of algebra |
| Offline use | Implemented and tested | Full journey with the server process stopped | `tests/frontend/test_offline.py` | Not tried on an Android phone |
| Python and JavaScript engines agree | Implemented and tested | Parsing, speech, Braille, checking and record codes compared | `tests/integration/test_kernel_parity.py` | |
| Data tables with several header rows | Implemented and tested | Arrow keys announce the full header path; percentage change solved | `test_app.py`, `test_tables.py` | |
| Photograph a printed question | Implemented; tested with rendered pages and a stand-in AI | Real phone photos and live Gemini not tested | `test_photo.py`, `test_photo_api.py`, `test_genai_workflow.py` | Needs the internet and a key. Does not check figures or tables in the photo |
| Circuit figures (PNG, JPEG, SVG) | Implemented and tested on clean drawings | Clear figure accepted, unclear one flagged, blank one refused | `test_diagrams.py`, `test_app.py` | Photographs and scanned pages not evaluated. Labels inside pictures are not read |
| Triangle figures | Implemented and tested on clean drawings | As above | `test_diagrams.py` | As above |
| Spoken input | Partial | Word grammar tested in three languages; microphone flow tested with a simulated recogniser | `test_speech.py`, `test_app.py` | Real microphones, accents and noise |
| Change-only speech of 16 syllables or fewer | Implemented and tested | All 34 worked-example steps fit when heard in the language of the problem | `test_announcements.py`, `scripts/svarabench.py` | With the app set to Tamil, three steps of problems written in Hindi or English still take 17, 20 and 25 |
| Hints that do not give the answer | Implemented and tested | 8 of 8 probes caught | `test_leakage.py` | Wording outside the known number words can still slip through |
| Transfer tasks and reduced support | Implemented and tested | Lines stay unchecked until the learner finishes | `test_app.py`, `test_api_v5.py` | No evidence yet that it improves learning |
| Assessment slate | Implemented and tested | No hints, checks, AI or voice; other pages never appear, even with a slowed browser | `test_app.py`, `test_api_v5.py` | The lock covers this app only, not the rest of the device |
| Change-evident record | Implemented and tested | Edited records are reported on the device and refused by the server | `test_app.py`, `test_api_v5.py` | It cannot show who wrote the record |
| Gemini assistance | Incompletely validated | Checks, labels and fallback tested against a stand-in | `test_genai_gateway.py`, `test_genai_workflow.py` | Never run against Google's service; needs a key and approval to spend |
| Nemeth and Bharati Braille files | Incompletely validated | Compared with Speech Rule Engine and liblouis | `test_packs_and_braille.py` | Review by a Braille transcriber; embossing |
| Accessibility of all screens | Incompletely validated | No axe-core violations in three themes; works at 320 px | `test_accessibility.py` | TalkBack and NVDA |
| Hindi and Tamil interface | Incompletely validated | Every text present in all three languages | build script, browser tests | Review by fluent speakers and maths teachers |
| Saving to the server, several profiles, erasing | Implemented and tested | Offline work saved on reconnection; erase removes device and server copies | `test_app.py`, `test_offline.py`, `test_api_v5.py` | |
| v4 API, v4 `.svara` files, v5.0 database | Implemented and tested | Old tests pass; a database made by the old code upgrades in place | `test_svaraganit_v4.py`, `test_api_v5.py` | Contract changes are listed in the changelog |

## Audit of claims

| Classification | Claims |
|---|---|
| Implemented and tested | Offline solving, exact step checking, tables, clean figures, assessment slate, records, saving, exports, keyboard use, v4 compatibility |
| Implemented, incompletely validated | Gemini assistance, Braille, translations, screen-reader support, spoken input |
| Partial | 16-syllable limit when the app and the problem use different languages; figures from photographs or scans |
| Not implemented | Reading labels inside pictures; device-wide exam lockdown; teacher accounts; proof of who wrote a record; languages other than Hindi, Tamil and English |
| Not tested | TalkBack, NVDA, Android phones, real microphones, live Gemini, Linux and macOS, many users at once, learning outcomes |
| Needs outside approval | Use in any official examination; formal IS 17802 conformance; public hosting; paid Gemini use |

## Next, in order of value

1. Test with TalkBack on a budget Android phone and NVDA on Windows, together with blind learners.
2. Have a Hindi teacher, a Tamil teacher and a Braille transcriber review the text and output.
3. Evaluate figures on real textbook scans, counting every wrong figure that is accepted.
