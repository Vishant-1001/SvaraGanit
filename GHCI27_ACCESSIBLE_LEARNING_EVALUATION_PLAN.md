# MEASURABLE LEARNING & ACCESSIBILITY VALIDATION PLAN — `SvaraGanit` (`स्वरगणित`)

> **Document ID:** `GHCI27_ACCESSIBLE_LEARNING_EVALUATION_PLAN.md`  
> **Cross-References:** [GHCI27_ACCESSIBLE_LEARNING_SCIENCE_REVIEW.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_SCIENCE_REVIEW.md) · [GHCI27_ACCESSIBLE_LEARNING_TECHNICAL_ARCHITECTURE.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_TECHNICAL_ARCHITECTURE.md) · [GHCI27_ACCESSIBLE_LEARNING_MVP_ROADMAP.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_MVP_ROADMAP.md)

---

## 1. Non-Confounded Two-Layer Validation Design

Official Track 2 guidelines (`AL01`) require testing on **real course material in ≥1 Indian language** and demonstrating a **measurable before-and-after on comprehension or access**. To uphold rigorous learning-science methodology (Phase 11), we **strictly separate**:
1. **Accessibility & System Transformation Accuracy** (*Can the learner perceive, navigate, and author the STEM material accurately with lower cognitive load?*); and
2. **Genuine Conceptual Learning & Transfer** (*Does solving with `SvaraGanit`'s faded scaffolding improve unassisted conceptual mastery and transfer, rather than merely reading out answers like `Photomath`?*).

---

## 2. Benchmark Dataset (`SvaraBench-NCERT-SCERT-v1` — 100% Real Indian Courseware)

We evaluate on **120 real problems and activities** drawn directly from publicly downloadable official Indian textbooks where Vidhi Legal Policy (`AL04`) documented severe screen-reader failure:
- **40 Hindi Problems:** NCERT Class 9 & 10 *Ganit* (*Linear Equations, Quadratic Equations, Triangles, Circles*) & *Vigyan* (*Ch. 11 Electricity DC Circuits, Ch. 9 Light Reflection/Refraction Ray Diagrams*).
- **40 Tamil Problems:** Tamil Nadu SCERT Class 9 & 10 *Kanitham* & *Ariviyal* (matching syllabus topics; `95.5%` baseline SCERT chapter inaccessibility, `AL04`).
- **40 Bilingual Hindi/English Competitive Quant & DI Items:** Public past-year **CUET-UG General Test & IBPS Clerk** Data Interpretation tables, bar/line charts, and 4-step ratio/percentage word problems (`AL12`).
- **Strict Hold-Out Rule:** 30 items (10 per subset) are used for prompt/CV calibration; **90 items are strictly held-out test items** never inspected during rule tuning.

---

## 3. Five Comparative Baselines

Every benchmark compares `SvaraGanit v3.0` against four realistic alternatives (`B1`–`B4`):
- **`B1` (Original PDF + Native Screen Reader):** Raw NCERT/SCERT PDF read with Android `TalkBack` / Windows `NVDA`.
- **`B2` (Conventional Assistive Stack):** `OCR / Mathpix -> MathML -> MathCAT + NVDA` (`AL11`) + static alt-text guidelines.
- **`B3` (Commercial Frontier VLM Assistant):** Raw `Gemini 2.5 Flash` / `GPT-4o` (`Be My AI` style prose image description + conversational tutoring).
- **`B4` (Manual Scribe Simulation):** Human reader reading the problem aloud on request while learner dictates steps verbally.
- **`B5` (`SvaraGanit v3.0` Proposed System).**

---

## 4. Quantitative Metrics, Ablations & Go/No-Go Thresholds

### Part A: Automated Technical & Cognitive-Load Benchmarks (90 Held-Out NCERT/SCERT/CUET Items)

| Metric | Operational Definition | Baseline Expectation (`B1` / `B3`) | `SvaraGanit` Target Threshold | Failure Threshold |
|---|---|---|---|---|
| **M1. Diagram Topological Grounding F1** | Node/edge precision & recall of extracted `MSEG` graph against human-annotated ground truth | `B1`: `0%` · `B3` (`GPT-4o`/`Gemini` raw): `<45%` (`AL10`) | **$\ge 86\%$ F1** on verified items + **$<3\%$ silent hallucination rate** (via `Z3` abstention) | Silent hallucination $>8\%$ |
| **M2. Vernacular Spoken-Math-to-AST Accuracy** | Exact `SymPy` equivalence of parsed operation across 200 recorded Hindi, Tamil, & code-mixed spoken math commands | Standard STT + raw regex `<52%` | **$\ge 90\%$** (within 1 read-back confirmation) | $<78\%$ |
| **M3. Serial Auditory Working-Memory Load** | Mean spoken syllables per derivation step + AST bracket-ambiguity rate | `B2`/`B3`: `42–160` syllables/turn | **$\le 16$ syllables/step** (`\ge 60%` load reduction) | $<30\%$ reduction |
| **M4. Misconception Diagnosis & Zero-Leakage Rate** | Exact match on 18 injected buggy algebra/circuit steps (`MathDial`-style) *without* leaking the final answer token | Raw LLM leaks answer `~25%–40%` (`AL17`) | **Diagnosis F1 $\ge 85\%$** AND **`0.0%` final-answer leakage** | Answer leakage $>2\%$ |

### Part B: Mandatory 4-Way Component Ablation Study
To prove every architectural component earns its complexity (Section 13.E), we evaluate four ablated builds on the 90 held-out items:
1. **`SvaraGanit` minus `OpenCV + SymPy/Z3 Gate`** *(raw VLM JSON)* $\to$ Quantifies exact drop in Diagram F1 and spike in silent spatial hallucinations (`M1`).
2. **`SvaraGanit` minus `AST Chunking & Step-Diff`** *(full-line MathML readout)* $\to$ Quantifies exact spike in syllable load and working-memory recall errors (`M3`).
3. **`SvaraGanit` minus `SymPy Answer-Redaction Gate`** *(raw Socratic LLM prompt)* $\to$ Quantifies answer-leakage rate and `MisconceptDialogue` drift (`M4`).
4. **`SvaraGanit` minus `Phonetic Code-Mixed Normalizer`** *(monolingual STT)* $\to$ Quantifies failure spike on Hinglish/Tanglish spoken math (`M2`).

---

### Part C: Controlled Human Accessibility & Learning Pilot Protocol (Within-Subjects Counterbalanced Crossover)

We explicitly distinguish **what is achievable with rigorous integrity before Jan 3, 2027** vs. **post-hackathon clinical scale**:

- **Pilot Sample ($N = 12\text{–}16$ Screen-Reader / Eyes-Free Participants):**
  - **Primary Cohort ($N = 6\text{–}8$ adult BLV university students & competitive-exam aspirants** recruited via Bengaluru/Mumbai college disability cells & blindness networks — adults who can provide direct informed consent during December without school winter-closure barriers!).
  - **Secondary Controlled Eyes-Free Cohort ($N = 6\text{–}8$ sighted Hindi/Tamil students operating strictly in `Screen-Curtain Blackout + TalkBack` mode** after a 15-minute `TalkBack` tutorial — logged **separately** in all tables and *never* pooled with lived-experience BLV participants!).
- **Counterbalanced Crossover Protocol (90 minutes per participant):**
  - *Pre-Test (15 min):* 4 baseline structural concept questions (2 DC circuits, 2 linear/geometry equations) to measure prior schema.
  - *Condition Control (`B1/B3`: PDF + TalkBack + standard VLM description, 25 min):* Topic Set A (counterbalanced across Hindi/Tamil).
  - *Condition Treatment (`SvaraGanit`, 25 min):* Matched-difficulty Topic Set B (using Stage 1 $\to$ Stage 2 faded guidance).
  - *Immediate Unassisted Post-Test & Transfer Test (20 min):* 4 **unassisted** problems (2 isomorphic, 2 structural transfer — e.g., mixed series-parallel circuit) where AI hints are turned **OFF**, measuring genuine learning rather than tool assistance!
  - *48-Hour Delayed Retention Check (10 min phone/PWA check):* 2 unassisted isomorphic problems 48 hours later + **NASA-TLX** cognitive load survey.
- **Target Human Pilot Thresholds:**
  1. **Independent Accessibility Task Completion:** `<20%` (`B1` TalkBack PDF) / `~45%` (`B3` raw VLM) $\to$ **`\ge 80%` with `SvaraGanit`**.
  2. **Unassisted Conceptual Post-Test & Transfer Score:** Statistically significant positive gain (Wilcoxon signed-rank test, $p < 0.05$) over `B3` (proving constructive authoring beats passive VLM answer/description listening).

---

## 5. Honest Reporting & Ethical Disclosure Commitments (Section 13.F)

In our Round 2 PPT, video, and GitHub repository, every table will carry an explicit **Evidence Tier Tag**:
- `[VERIFIED AUTOMATED BENCHMARK — N=90 NCERT/SCERT/CUET Items]`
- `[PILOT ADULT BLV USABILITY & CROSSOVER — N=X]`
- `[EYES-FREE SCREEN-CURTAIN CONTROLLED TEST — N=Y]`
- `[NOT YET CLINICALLY VALIDATED — Longitudinal K-12 Classroom RCT Planned for Q1–Q2 2027]`

We will **never** claim medical/clinical therapy outcomes or extrapolate adult pilot numbers as K-12 board-exam pass-rate proof without longitudinal school trials.
