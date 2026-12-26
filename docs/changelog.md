# SvaraGanit implementation changelog

## 26 December 2026: teacher and student, and a balance you can hear

**Added**

- **Class.** A teacher sends an equation or a chemical equation under an 8-character code. The student solves it, checks a list of possible typing slips and sends it. The teacher sees every line and comments on any of them. The student hears the comment on that line.
- **Hear the balance** (`Alt+9`). Each side is a note. Same note: level. Different notes: tipped, with the heavier side lower. Every result is also spoken and drawn. Not offered in "New problem, no help", where it would give away the check.
- **Balance a chemical equation.** Atoms are counted by fixed rules, the same in Python and JavaScript. Works offline.
- The database gains three tables. An existing one upgrades in place.

**Fixed**

- A question such as `5x = 10` was taken for a known value, so no equation was found.
- If the connection dropped while the app was starting, a status text could be missing.

**Result:** 383 tests pass. No teacher or student has used this yet.

**Note:** the strategy had frozen new features until blind learners had tried the app. The team chose to build this first. Learner testing is still the most important next step.

## 23 December 2026: one product, one task

The product is now only this: take one equation from a page or typed text to a finished solution. Reasons are in the [strategy](SVARAGANIT_FINAL_PRODUCT_STRATEGY.md).

**Removed from the app:** data tables, circuits, triangles, assessment slate, record codes, Braille files, and import of files. The server code remains, off by default (`SVARA_LAB=1`).

**Added or changed**

- 18 practice problems, covering six skills in each language, replace the 10 mixed ones.
- Questions with two unknowns, a non-linear equation or no single answer are refused at the start.
- A third reading of a photo when the first two differ, shown as a count.
- The current line sits beside the actions, and `Alt+8` reads it.
- Hints for combining like terms and for an unknown on both sides.
- An independent check of 2,800 random steps is part of the tests.

**Fixed:** see the [evaluation report](SVARAGANIT_EVALUATION_REPORT.md). 353 tests pass.

**Compatibility:** work saved earlier with circuits, tables or the assessment slate can be read and saved as a teacher page, but not continued.

## 23 December 2026: photograph a question

- New photo screen, now the first choice on the home page, in all three languages.
- The device judges the photo before it is sent. The server has it read twice and reports every difference.
- AI suggestions that already give the answer, such as `n = 7`, are now refused before they reach the learner in every case.
- `scripts/photobench.py` scores real photos against live Gemini. It has not been run yet.

## 23 December 2026: repository reorganised

The app moved from `svaraganit_v4/` to `app/`, and the documents into `docs/`, `submission/`, `internal/`, `research/` and `archive/`. No app behaviour changed. Older entries below use the old paths.

## 23 December 2026: shorter step announcements

| Files | Reason | New behaviour | Test | Result | Limitations |
|---|---|---|---|---|---|
| `ast_engine.py`, `static/js/kernel.js`, `scripts/build_shared_data.py` | Five worked steps took more than 16 syllables, and one hid part of the line | Over the limit, the app names the values put in, the move made on both sides, or the old and new part. It does so only when that is unambiguous | `test_announcements.py`, `test_kernel_parity.py` | 34 of 34 steps fit; 245 tests pass | With the app set to Tamil, three steps of problems written in Hindi or English still take 17, 20 and 25 |
| `lexicon.py`, `static/js/kernel.js` | The English counter was wrong for words such as "is", "sides" and "ninety" | Matches hand counts for 64 words the app uses | `test_announcements.py` | Pass | Still an estimate |

## 23 December 2026: v5.0 completed

**Result:** 240 of 240 tests and 24 of 24 benchmark items pass. Work is on branch `build/v5-complete`. The starting point is tagged `v5-imported-baseline`.

| Files | Reason | New behaviour | Test | Limitations |
|---|---|---|---|---|
| `static/js/*`, `index.html`, `styles.css`, `sw.js`, `locales/`, `data/` | The old page depended on the server and covered few of the screens | Complete web app in three languages that works offline | `tests/frontend/` | Not used with a real screen reader |
| `static/js/kernel.js`, `scripts/build_shared_data.py` | Checking was not possible offline | The maths engine runs in the browser from the same data as Python | `test_kernel_parity.py` | Two engines to maintain |
| `verification.py`, `ast_engine.py`, `pedagogy.py` | Steps were not checked against known values throughout | Exact checking and eight mistake rules | `test_verification.py` | Supported algebra only |
| `diagrams/`, `schematics.py`, `concordance.py` | Figures were accepted by counting loops, which let wrong circuits through | The full labelled graph must agree with the text; doubt is disclosed | `test_diagrams.py` | Clean drawings only |
| `tables.py` | Multi-row headers and missing values were unreliable | Header paths, spans, missing values and cell calculations | `test_tables.py` | 60 rows by 24 columns |
| `speech.py`, `lexicon.py`, `leakage.py` | Number words were incomplete, and hints could reveal answers in words | Numbers 0 to 9999 in three languages, mixed numbers, stronger answer check | `test_speech.py`, `test_leakage.py` | Real audio not tested |
| `session.py`, `storage.py`, `api.py` | Records could be reset, and profiles were not separated | Append-only records, private profiles, offline saving, database upgrades | `test_api_v5.py`, `test_security.py` | Records do not prove authorship |
| `genai_gateway.py`, `compiler.py` | AI output needed stricter control | Optional, checked and labelled, with a rule-based fallback | `test_genai_gateway.py`, `test_genai_workflow.py` | Not run against live Gemini |
| `braille.py`, `exports.py`, `acr.py` | Exports were incomplete | Nemeth and Bharati files, teacher page, JSON record and self-report | `test_packs_and_braille.py`, `test_app.py` | No expert review |
| `scripts/svarabench.py`, `benchmarks/` | Some old benchmark figures were typed in, not measured | Every figure is computed | The runner itself | Items written by the team |
| `requirements*.txt`, `.env.example`, `scripts/start.*`, `scripts/test.ps1` | Setup was not repeatable | Pinned packages and one-command start and test | Installed in a clean environment | `start.sh` not run |

### Faults found during final testing and fixed

- A table row whose only value was blank was mistaken for a header.
- One transfer task had the same answer as its worked example.
- "One and a half" was not recognised as a number, so a hint could have revealed such an answer.
- Two tabs saving at the same moment could overwrite each other. The check and the save are now a single step.
- The page scrolled sideways at 320 px with very large Hindi text.
- `scripts/test.ps1` left out the AI workflow test and could have missed a crashed group.

Two browser tests failed now and then because they read the page too early. Slowing the browser reproduced both. The tests now wait for the right state, and the assessment test also checks that no other page is ever displayed.

### Changes to earlier behaviour

- The assessment is called "Offline assessment slate", no longer "certified". The v4 test was updated.
- A drawing of bare wires with no readable components is now Tier 3. The v5.0 test was updated.
- The gateway no longer contains a mock reply. Its v5.0 test now exercises the real validation.
- The old `static/app.js` moved to `archive/v4_baseline/v5_0_frontend/app.js`.

---

# Earlier record, 7 December 2026

The text below is unchanged. Its test counts and claims describe the earlier build.

# SVARAGANIT v5.0 — IMPLEMENTATION CHANGELOG (`baseline-v4` $\longrightarrow$ `v5-refoundation`)

> **Deliverable:** `SVARAGANIT_IMPLEMENTATION_CHANGELOG.md`  
> **Git Baseline Snapshot:** Branch `baseline-v4` (`commit 8c7980b51e2b7768b88d618a3efe2b501bb127e2` — 100% of original `v3` and `v4` files preserved untouched)  
> **Active Refoundation Branch:** `v5-refoundation`  
> **Automated Test Status:** **`18 / 18 PASSED` in `6.82 s`** (`10/10` original `test_svaraganit_v4.py` + `8/8` new `test_svaraganit_v5_refoundation.py` in `svaraganit_v4/test_execution_report_v5.log`)

---

## 1. File-by-File Engineering Changelog in `svaraganit_v4/`

| File Path | Action | Summary of Engineering Changes & Forensic Defects Fixed |
| :--- | :---: | :--- |
| `pyproject.toml` | **Modified** | Upgraded package version to `5.0.0` with updated full-stack metadata while preserving zero-paid-dependency Python 3.11+ compatibility. |
| `svaraganit/models.py` | **Modified** | Added `TableCellSpec`, `DataTableSpec`, `IS17802CriterionStatus`, `IS17802ConformanceReport`, `enclosed_hole_cycles` & `dangling_endpoints` on `PixelTopologySummary`, `confidence` & `provenance` on `ASTIntent`, and `prose_givens` / `data_table` / `problem_statement` on `SvaraPack` (100% backward-compatible with `v4.0` schemas). |
| `svaraganit/ast_engine.py` | **Modified** | **(1) Fixed `FGA-09` Security Bug:** Added `sanitize_math_expression()` whitelist & `UnsafeExpressionError` before `sp.sympify()` blocking dunder/import eval injection. **(2) Fixed `FGA-03` Crash:** Implemented `apply_ast_intent()` executing `INVERT_BOTH_SIDES`, `ADD/SUB/MUL/DIV_BOTH_SIDES`, and `SUBSTITUTE_GIVEN`. **(3) Cognitive-Load Optimality Guard:** Improved `compute_concise_step_diff()` so short terminal equations (`x = 7`) never incur redundant `"changed to:"` syllable bloat. |
| `svaraganit/pedagogy.py` | **Modified** | **(1) Fixed `FGA-04` Missing Numerals:** Replaced partial 23-entry regex table with full algorithmic trilingual (`hi`/`ta`/`en`) `0–9,999` + script-digit + fractional/decimal spoken parser (fixing missing `7` `सात`/`ஏழு`!) + SVO/SOV two-sided spoken structural actions + punctuation-aware `_wb()` (`!`, `?`, `।`). **(2) Fixed `FGA-03` Given Validation:** Added `prose_givens` substitution equivalence + expanded from 4 to **8 deterministic STEM/DI misconception classifiers** (`DISTRIBUTIVE_EXPANSION_INCOMPLETE`, `DIVISION_ONE_TERM_ONLY`, `PERCENT_BASE_REVERSAL_DI`, `WRONG_GIVEN_SUBSTITUTION`). **(3) Fixed `FGA-06` Scrubber Bypass:** Upgraded `scrub_answer_leakage()` to block Hindi/Tamil number words (`चार`, `நான்கு`), script digits (`४`), and equivalent fractions (`12/3`, `3/2`, `4.0`). |
| `svaraganit/extractors.py` | **Added (`New`)** | **Fixed `FGA-05` Stub Gap:** Implemented `analyze_raster_topology_numpy()` (computing gradient sharpness, 8-connected wire components, Guo-Hall endpoints/junctions, and exact cyclomatic Betti cycle rank $\beta_1$ via Kong-Rosenfeld planar background cavity BFS), `extract_prose_givens()`, `compile_data_table()`, and header-pinned `verbalize_table_cell()`. |
| `svaraganit/genai_gateway.py` | **Added (`New`)** | **Fixed `FGA-04` Missing GenAI Module:** Implemented bounded, schema-validated `GenAIGateway` supporting opt-in live `GEMINI_API_KEY` via stdlib HTTPS (`0` unapproved spend), confidence gating (`>=0.75`), symbol-table enforcement, answer-redacted hint generation, and transparent `offline_fallback` provenance. |
| `svaraganit/storage.py` | **Added (`New`)** | **Fixed `FGA-07` Ephemeral RAM Loss:** Implemented `SQLiteSessionStore` (`WAL` mode, parameterized SQL) persisting sessions, step ledgers, and `TIER_2` teacher confirmations across restarts. |
| `svaraganit/accessibility_and_exam.py` | **Modified** | **(1) Fixed `FGA-02` Double-Focus Bug:** Upgraded `render_accessible_disclosure_html()` to emit recursive expandable chunk trees with `aria-hidden="true"` on parallel `<math>` in Indic modes (`has_duplicate_sr_focus == False`). **(2) Fixed `FGA-07` Hash Spoofing:** Salted `DerivationSession._compute_hash()` with `pack_id|mode.value`. **(3) Fixed `FGA-08` Braille Bugs:** Fixed contiguous multi-digit Bharati numeric indicator (`"10" -> "⠼⠁⠚"`) and added all missing Nemeth operators (`⠡`, `⠤`, `⠘...⠐`, `⠰`). **(4) Added `generate_is17802_acr_report()`.** |
| `svaraganit/curriculum_packs.py` | **Added (`New`)** | Built 6 authentic offline-ready trilingual `.svara` packs (`NCERT Class 10 Hindi Circuit` verified via real `NumPy` raster bitmap, `TN SCERT Class 9 Tamil Algebra`, `IBPS/CUET Rural SHG DI Table`, `NCERT Hindi Distributive Algebra`, `NCERT Triangle Geometry`, and `TIER_2 Ambiguous Scan Demo`). |
| `svaraganit/api.py` | **Modified** | Kept 100% `/api/v4/*` route compatibility while adding `/api/v5/packs`, `/api/v5/compile`, `/api/v5/sessions/{id}/preview-intent`, `/api/v5/sessions/{id}/teacher-confirm`, `/api/v5/acr`, SQLite backing, and root PWA static serving (`/`, `/manifest.json`, `/sw.js`, `/static/*`). |
| `svaraganit/static/*` (`index.html`, `styles.css`, `app.js`, `sw.js`, `manifest.json`) | **Added (`New`)** | **Fixed `FGA-01` Missing UI:** Built complete `<80 KB` zero-build Offline-First Screen-Reader Web PWA with interactive chunk folding, 2D Header-Pinned DI Table navigation, 4-Tile Structural Action Bar (`Alt+1..4`), `200 ms` silence-gated Web Speech + `<1s` Read-Back dialog, `TIER_2` 10s Teacher Confirm UI, `19.6:1` High-Contrast Yellow-on-Black theme, Service Worker offline caching, and standalone client JS fallback kernel. |
| `svaraganit/benchmark_runner.py` | **Added (`New`)** | Implemented reproducible 24-item trilingual `SvaraBench-v5-Core` + 8 adversarial answer-leakage probes + 5-way ablation runner generating `benchmark_results_v5.json`. |
| `tests/test_svaraganit_v5_refoundation.py` | **Added (`New`)** | Added 8 comprehensive full-stack regression, security, raster Betti, DI table, GenAI gateway, ARIA single-focus, mode-salted SQLite, and benchmark tests alongside all 10 untouched `tests/test_svaraganit_v4.py` tests (`18/18` passing). |
