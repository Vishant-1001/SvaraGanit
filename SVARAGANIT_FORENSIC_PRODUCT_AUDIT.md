# SVARAGANIT — INDEPENDENT FIRST-PRINCIPLES FORENSIC PRODUCT & CODEBASE AUDIT

> **Deliverable:** `SVARAGANIT_FORENSIC_PRODUCT_AUDIT.md`  
> **Historical Baseline Preserved:** Untouched `v3/v4` snapshot committed on Git branch `baseline-v4` (`commit 8c7980b`) and archived at [SVARAGANIT_FORENSIC_PRODUCT_AUDIT_V4_HIST.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/archive_v4_baseline/SVARAGANIT_FORENSIC_PRODUCT_AUDIT_V4_HIST.md).  
> **Audit Scope:** Independent first-principles audit of `SVARAGANIT_FINAL_PRODUCT_SPECIFICATION_V4.md`, `SVARAGANIT_FINAL_TECHNICAL_ARCHITECTURE_V4.md`, `SVARAGANIT_BUSINESS_MODEL_AND_UNIT_ECONOMICS_V4.md`, and **every line of executable source code** in [`svaraganit_v4/`](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/svaraganit_v4) (`1,579` LoC across 7 Python files).

---

## 1. Executive Reality Check: Written Specification vs. Actual Repository Truth

The previous `v4.0` documentation presents SvaraGanit as an *"Eyes-Free Multi-Step STEM Derivation Workspace, 3-Way Verified Diagram/Table Compiler, and Certified Scribe-Free Exam Slate"* with a 12-stage PWA user journey, 4-Tile Action Bar, 400% zoom reflow, Data Interpretation tables, and Gemini 2.5 Flash compilation.

**Inspecting the actual repository (`svaraganit_v4/`) reveals a stark gap between specification and reality:**
- `svaraganit_v4/` is a **headless Python backend package (`1,246` library LoC + `333` test LoC) passing `10/10` unit/API tests (`2.12 s`), with ZERO playable frontend UI, ZERO actual GenAI model integration, ZERO pixel/table extraction code, and SIX reproducible logic/accessibility bugs inside the implemented Python modules themselves (`FGA-01` through `FGA-08`).**
- A blind learner, special educator, or GHCI 27 judge cloning the repository today **cannot open a browser, explore an equation, navigate a Data Interpretation table, click a 4-Tile action button, or complete a single problem end-to-end.**

---

## 2. First-Principles Evaluation Across Seven Mandatory Dimensions (Part III, Section 4)

### 4.1 Problem Validity — *VERDICT: HIGHLY VALID, FREQUENT & URGENT (`9.1 / 10`)*
- **What Learners Actually Do Today:**
  1. *Reading Barrier:* `63.6%` of NCERT and `95.5%` of Tamil Nadu/Telangana SCERT PDFs fail screen readers (`Vidhi 2021`). Upstream tools like `I-Stem NClude` (`istemai.com`) or `Sugamya Pustakalaya` help convert textbooks into *readable* static text/MathML, and `MathCAT v0.7.8` (`NVDA 2026.1+`) reads *English* MathML — **but `MathCAT` still speaks zero Indian languages (`hi`, `ta` = 0 as of Nov 16, 2026)**.
  2. *The Unsolved "Doing Mathematics" Barrier:* Even when a problem is read aloud, **how does a blind learner actually work out a 5-step algebraic equation, resistor network, or IBPS Data Interpretation table?**
     - Physical **Taylor Frames** overwrite pegs in place, erasing intermediate steps so neither student nor teacher can trace an algebraic mistake (`Vision Empower MathPad 2024`; `XRCVC 2024`).
     - Mental arithmetic collapses past 2–3 variables due to phonological working-memory decay (`Maffia et al. 2025`).
     - **Human Scribes** strip privacy and independence, are unavailable for daily 10 PM homework, and are actively being phased out in favor of screen-reader computer testing under Supreme Court mandates (*Yash Dodani v. UoI*, Dec 2024 – Nov 30, 2026).
- **Specificity Check:** The problem is **not** "explain science concepts via AI chat" (already Commoditized). The acute, urgent, unserved problem is **eyes-free, scribe-free multi-step mathematical & tabular problem solving from daily practice to exam submission in Hindi, Tamil, and Indian English**.

### 4.2 User & Stakeholder Validity — *VERDICT: CLEAR VALUE CHAIN, NEEDS TIGHTER INITIAL WEDGE (`8.2 / 10`)*
- **Who Experiences the Pain:** Blind and low-vision secondary learners (`Grades 8–10`) and RPwD `4%`-quota competitive-exam aspirants (`CUET-UG`, `IBPS`, `SSC`) + motor-impaired/dysgraphic learners who cannot handwrite derivations.
- **Who Uses the Output Daily:** Learners (eyes-free derivation workspace) AND **mainstream sighted math/science teachers & invigilators** (who cannot read Nemeth/Bharati Braille and require clean printed step-by-step HTML/PDF sheets + 10-second visual confirmation on ambiguous diagram scans).
- **Who Influences Adoption:** College Equal Opportunity / Enabling Unit coordinators, NGO resource centers (`XRCVC`, `Vision Empower`, `Saksham`, `I-Stem`), and test-prep accessibility leads.
- **Who Actually Pays:** **Institutions — never individual disabled students.** Specifically: (1) Competitive-exam test-prep platforms & bank-CSR PwD scholarship batches, and (2) University/Autonomous College Enabling Units (`UGC`/`NAAC` inclusive-education budgets).

### 4.3 End-to-End User Experience Audit — *VERDICT: BROKEN IN CURRENT REPO (`3.5 / 10` ACTUAL CODE vs. `8.5 / 10` DESIGN)*
Evaluating the *actual* `svaraganit_v4/` repository from first interaction to export exposes broken links at almost every stage:
1. **Discovery & Onboarding:** *Missing.* No HTML/JS web application or PWA exists.
2. **Content Import & Problem Interpretation:** *Broken.* `api.py` requires callers to POST pre-parsed `ProseGivens`, `PixelTopologySummary`, and `MSEGScene` JSON. There is **zero prose-givens parser, zero image/raster wire analyzer, and zero table parser**.
3. **Mathematical Exploration:** *Broken & Accessibility-Defective (`FGA-02`).* `render_accessible_disclosure_html()` emits a non-interactive `<button aria-expanded="false">` with **no JavaScript click/key handler and no child chunk DOM**, followed immediately by `<div class="sr-mathml" aria-hidden="false"><math>...</math></div>` — forcing `TalkBack`/`NVDA` to double-read every expression (once in Hindi, once in English/raw symbols)!
4. **Derivation & Answer Construction:** *Partially Broken (`FGA-03`, `FGA-04`).*
   - Typing raw ASCII equations (`1/R_p = 3/12`) via `TestClient` works.
   - Speaking `"invert both sides"` / `"ulta karo"` returns `ASTIntent(action="INVERT_BOTH_SIDES", operand_expr=None)` which **`api.py` passes straight into `parse_equation_to_ast`, crashing with `HTTP 400`**!
   - Speaking `"x बराबर सात"` (`x = 7`) or `"x बराबर पंद्रह"` (`x = 15`) **crashes with `OutOfSymbolTableError`** because `_SPOKEN_TOKEN_MAP` omitted `7`, `11`, `13–17`, `19+`!
   - Substituting known problem givens (`1/R_p = 1/R_2 + 1/R_3` $\to$ `1/R_p = 1/6 + 1/12`) is **falsely marked mathematically invalid** because `check_step_and_diagnose_misconception` has no `known_givens` parameter!
5. **Offline Operation & Persistence:** *Missing.* `_SESSIONS` is an ephemeral Python `dict` lost on server restart; no client offline engine, Service Worker, or SQLite persistence exists.

### 4.4 Product Coherence & Ruthless Feature Triage
Does every feature in `v4.0` reinforce **one coherent core outcome** (*independent eyes-free multi-step quantitative & STEM problem solving from guided practice to locked exam submission*)?
- **Coherent Core:** `SvaraAST` chunk explorer + Indic `स्वर-पाठ` verbalizer + Dual Voice/4-Tile structural step ledger + Given-aware `SymPy` answer-blind hints + Zero-AI Locked Exam Slate + Dual Teacher/Braille Export.
- **Incoherent / Under-Implemented Sprawl Identified:**
  - Claiming **4 separate visual extraction domains** (Algebra, Multi-Header DI Tables, DC Circuits, Planar Geometry) when **zero** visual/table extractors were coded created dangerous surface area. In our refoundation, we make **Algebra + Multi-Header DI Tables + Verified DC Circuit/Triangle Topology** genuinely executable end-to-end with real parsers and raster Betti analysis, and explicitly defer freeform chart OCR and complex polygon proofs.

### 4.5 Technical Viability Audit — *8 Concrete Code-Level Defects Verified (`FGA-01` to `FGA-08`)*

| Defect ID & Severity | Exact File & Lines | Independent Verification & Root Cause | Real-World Failure Impact |
| :--- | :--- | :--- | :--- |
| **`FGA-01` (`CRITICAL`)** | Repository-wide (`svaraganit_v4/`) | Zero HTML/CSS/JS frontend, PWA manifest, Service Worker, keyboard navigation, or 4-Tile Action Bar exists anywhere on disk. | Product cannot be used by any learner or demonstrated live without building a real accessible web app. |
| **`FGA-02` (`CRITICAL`)** | `accessibility_and_exam.py` L101–110 | Emits `<button aria-label="{folded_label}">` AND sibling `<div class="sr-mathml" aria-hidden="false"><math>...</math></div>` simultaneously, with no JS disclosure tree for `aria-expanded`. | Screen reader announces every equation **twice** (Hindi `aria-label` + English MathCAT / broken TalkBack symbols), and users cannot expand `[भिन्न खंड]` chunks! |
| **`FGA-03` (`CRITICAL`)** | `pedagogy.py` L56, L107–139; `api.py` L88–97 | (a) `ASTIntent` structural actions (`INVERT_BOTH_SIDES`, `ADD_BOTH_SIDES`, `SUBSTITUTE_GIVEN`, etc.) have **no execution function** — `api.py` passes raw utterance text to `SymPy` when `operand_expr is None`! (b) `check_step_and_diagnose_misconception` lacks `known_givens`, rejecting valid formula-to-number substitutions! | Voice commands like *"ulta karo"* crash with HTTP 400, and valid NCERT physics steps (`I = V/R` $\to$ `I = 12/8`) are graded WRONG! |
| **`FGA-04` (`CRITICAL`)** | `pedagogy.py` L17–41 & Repository-wide | (a) `_SPOKEN_TOKEN_MAP` omits basic numbers including **`7` (`सात` / `seven` / `ஏழு`)**, `11`, `13–17`, `19–100+`, decimals, and 2-sided voice commands. (b) **Zero GenAI code** exists anywhere in `svaraganit_v4/` (violating GHCI 27's core GenAI requirement!). | Saying *"x equals seven"* in Hindi/Tamil/English crashes; judges inspecting the repo find zero GenAI integration. |
| **`FGA-05` (`HIGH`)** | `concordance.py` L48–144 | `verify_scene_3way_concordance` consumes pre-filled `PixelTopologySummary` & `ProseGivens` structs, with **zero raster/image Betti extractor, zero prose parser, and zero multi-header DI table engine**. | Beachhead #1 (`IBPS/SSC/CUET` Data Interpretation tables) and live image/diagram compilation do not actually exist in code. |
| **`FGA-06` (`HIGH`)** | `pedagogy.py` L202–215 | `scrub_answer_leakage` checks literal ASCII tokens (`"4"`, `"1.5"`) via regex only. | LLM hints containing `"चार"` (`4`), `"डेढ़"` (`1.5`), `"நான்கு"` (`4`), `"4.0"`, or `"12/3"` bypass the scrubber and leak the final answer! |
| **`FGA-07` (`MEDIUM-HIGH`)** | `accessibility_and_exam.py` L148–150; `api.py` L24 | SHA-256 chain hashes `prev_hash|step_idx|expr` **without `workspace_mode` or `pack_id`**; `_SESSIONS` is an unpersisted RAM dict. | A hint-assisted `guided_practice` step chain produces the same hash as an `exam_slate` chain; server restart wipes all student work. |
| **`FGA-08` (`MEDIUM`)** | `accessibility_and_exam.py` L55–84 | `text_to_bharati_braille_unicode("10")` repeats numeric prefix `⠼` per digit (`⠼⠁⠼⠚` instead of `⠼⠁⠚`); `ast_to_nemeth_unicode_preview` silently drops `sub`, `mul`, `pow`, `neg` operators! | Malformed multi-digit Bharati Braille and broken Nemeth math expressions (`2*x - 4` rendered without `*` or `-`). |

### 4.6 Product-Market & Adoption Validity — *VERDICT: CREDIBLE WITH `I-STEM` REPOSITIONING (`8.0 / 10`)*
- **What Works:** Keeping learner access `₹0` while selling an institutional B2B Embed SDK & Campus Portal (`₹14,999–₹29,999/mo`) to Indian competitive-exam platforms and university Enabling Units aligns with real post-2025 Supreme Court (`Yash Dodani`, `Pragya Prasun`) and UGC/NAAC compliance budgets.
- **What Had to Be Corrected:** `v4.0` failed to account for **`I-Stem` (`istemai.com` / `NClude`)**, which already partners with Indian universities for static STEM PDF-to-HTML/Word remediation. Repositioning `SvaraGanit` as **the active eyes-free solving & scribe-free exam workspace that plugs downstream into `I-Stem` / `NCERT` / mock-test banks** turns `I-Stem` from an unacknowledged competitor into a natural ecosystem channel partner, while adding built-in **IS 17802 Machine-Readable JSON Accessibility Conformance Reports (`ACRs`)** aligns directly with DEPwD's July 2026 regulatory trajectory.

---

## 3. Overall Forensic Verdict (Section 4.7)

| Audit Question | Honest Evidence-Backed Answer | Uninflated Baseline Score |
| :--- | :--- | :---: |
| **Is the underlying problem worth solving?** | **YES.** Non-visual multi-step mathematical & tabular derivation without a human scribe in Indian languages is an acute, high-frequency barrier with zero complete solution. | **9.1 / 10** |
| **Is the current product direction strong?** | **YES, conceptually** — uniting structure-chunk reading, echo-safe derivation, answer-blind `SymPy` tutoring, and a zero-AI Exam Slate is genuinely compelling. | **8.5 / 10** |
| **Is the current product scope appropriate?** | **NEEDS FOCUSED EXECUTION.** All claimed MVP domains (Algebra, DI Tables, Circuits/Triangles) must have real parsers & UI rather than hand-crafted JSON stubs. | **6.8 / 10** |
| **Is the differentiation real?** | **YES, once properly bounded** against `MathVoice` (1-line English voice editor) and `I-Stem`/`Kanak` (static document converters). | **8.3 / 10** |
| **Is the current implementation competitive for GHCI 27 today?** | **NO — NOT WITHOUT THIS REFOUNDATION (`5.4 / 10` actual repo today).** A headless backend missing a learner UI, GenAI module, numeral `7`, structural intent execution, given-substitution support, and double-speak-free DOM will fail live technical judging. | **5.4 / 10 *(Actual Repo Before Refoundation)*** |
| **What must change to make it a Tier-1 contender?** | Fix all 8 defects (`FGA-01`–`FGA-08`), build the real Screen-Reader-First offline-capable Web PWA, implement the Structured GenAI Gateway + `NumPy` Raster Betti Analyzer + Multi-Header DI Table Engine + SQLite persistence, and execute the reproducible `SvaraBench` validation suite. | **Target: `>= 9.0 / 10`** |
