# SVARAGANIT v4.0 — FINAL PRODUCT SPECIFICATION (FIRST-PRINCIPLES REDESIGN)

> **Deliverable:** `SVARAGANIT_FINAL_PRODUCT_SPECIFICATION_V4.md`  
> **Supersedes:** [GHCI27_ACCESSIBLE_LEARNING_FINAL_PRODUCT_SPEC.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_FINAL_PRODUCT_SPEC.md) (`v3.0`, preserved for traceability)  
> **Track Alignment:** GHCI 27 Hackathon — Track 2: *Accessible Learning* (`SV01`, `SV02`)  
> **Companion Architecture & Code:** [SVARAGANIT_FINAL_TECHNICAL_ARCHITECTURE_V4.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/SVARAGANIT_FINAL_TECHNICAL_ARCHITECTURE_V4.md) · [`svaraganit_v4/`](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/svaraganit_v4)

---

## A. Product Positioning & Identity Decision

- **Final Product Name:** **`SvaraGanit` (`स्वरगणित`)** — *Retained deliberately.* Independent search verified zero brand/software collisions, and the name (*`Svara` = structured prosodic voice/tone; `Ganit` = mathematics & quantitative reasoning*) accurately captures our narrowed, high-integrity mission.
- **Category Positioning:** **An Eyes-Free Multi-Step STEM Derivation Workspace, 3-Way Verified Diagram/Table Compiler, and Certified Scribe-Free Exam Slate** for blind and low-vision learners in **Hindi, Tamil, and Indian English**.
- **Target Learner (Single Primary Initial Segment):** Blind and low-vision (BLV) secondary students (**Grades 8–10**) and **RPwD 4%-quota competitive-exam aspirants (`CUET`, `SSC`, `IBPS`)** operating Android smartphones (`TalkBack`) or low-cost Windows laptops (`NVDA`).
- **Primary Use Case & Learning Context:** Independent daily STEM homework/mock-test problem solving (`Guided Practice Mode`) and compliant scribe-free classroom/mock testing (`Certified Offline Exam Slate Mode`) across **Algebra, Multi-Header Data Interpretation Tables/Charts, Series-Parallel DC Circuits, and Planar Triangle/Polygon Geometry**.
- **Primary Problem Solved:** `63.6%` of NCERT and `95.5%` of State SCERT PDFs fail screen readers (`SV04`), `MathCAT` and `MathVoice` speak **zero Indian languages** (`SV12`, `SV13`), raw VLMs hallucinate `<20%` of STEM diagrams (`SV19`), and traditional **Taylor Frames** erase intermediate steps (`SV06`, `SV11`) — forcing blind Indian students to abandon STEM after Grade 7 (`SV05`) or depend on human scribes (`SV08`, `SV09`).
- **Value Proposition:** `SvaraGanit v4.0` transforms inaccessible Hindi, Tamil, and English STEM problems, tables, and schematics into **screen-reader-native structure chunks** and gives learners an **echo-safe voice + 4-tile algebraic derivation ledger** that provides answer-blind `SymPy` misconception hints during practice and locks into a **zero-AI, tamper-evident offline slate** during exams.
- **Core Measurable Outcomes:**
  1. *Accessibility Outcome:* Independent scribe-free multi-step problem completion (`<20%` raw PDF + `TalkBack` baseline $\to$ **`>=80%` engineering/pilot target**) with **`>=60%` fewer spoken syllables per step** (`<=16` syllables/diff) and **`0%` `TalkBack` double-speaking collisions**.
  2. *Integrity & Learning Outcome:* **`0%` silent false-verified diagram topology swaps**, **`0.0%` final-answer leakage** during hints, and statistically positive gain on **unassisted near-transfer post-tests**.
- **Why `SvaraGanit v4.0` Must Exist:** Because *reading* an equation (`MathCAT`) or *dictating one English LaTeX formula* (`MathVoice`) is not *doing mathematics*. Blind learners in India need externalized non-visual working memory that works in their language, respects cognitive load, and is legally admissible from homework to the exam hall (`SV08`, `SV09`).

---

## B. Target Audience, Stakeholders & Initial Boundaries

| Stakeholder Role | Exact Entity | Role in Ecosystem |
|---|---|---|
| **Primary User & Beneficiary** | Blind & low-vision students (Grades 8–10; `CUET`/`SSC`/`IBPS` Quant/DI aspirants) in Hindi, Tamil, & English (**₹0 free forever**). | Daily problem exploration, multi-step derivation, practice remediation, and scribe-free test submission. |
| **Secondary Beneficiary** | Learners with severe dysgraphia or upper-limb motor disabilities (`RPwD` writing accommodation group, `SV08`, `SV14`) + Mainstream Sighted Math/Science Teachers. | Alternative voice/4-tile derivation input; instant Sighted-Teacher Print HTML/PDF grading instead of decoding Braille (`SV11`). |
| **Primary Paying Customer #1 (Initial Wedge)** | **Indian Competitive-Exam & Test-Prep Platforms (`Adda247`, `Testbook`, `Oliveboard`, `PhysicsWallah`) & University Equal Opportunity / Enabling Units.** | Purchases `SvaraGanit` Embed SDK / Institutional Portal (`₹14,999–₹39,999/mo`) to satisfy Supreme Court & UGC/RPwD screen-reader exam/practice mandates (`SV09`). |
| **Primary Paying Customer #2** | **Indian & Regional STEM Workbook Publishers (`Oswaal`, `S. Chand`, `Arihant`) + CSR Inclusive-STEM Sponsors (`SBI/Wipro/Tech Mahindra Foundation`).** | Purchases bulk verified `.svara` + standard `EPUB3+MathML` workbook conversion and sponsors state-board packs. |

**Explicit Initial Boundaries (What `SvaraGanit v4.0` Does NOT Claim to Do in MVP):**
- Does **not** claim autonomous formal verification on freeform biology illustrations, 3D solid projections, organic chemistry rings, or curved-mirror ray optics (explicitly deferred/abstained).
- Does **not** target d/Deaf ISL translation or sighted visual dyscalculia manipulatives.
- Ships deep, tested spoken-math grammars in **Hindi, Tamil, and Indian English** first (Marathi & Kannada follow via modular locale packs).

---

## C. Complete 12-Stage User Journey (Including Failure & Offline States)

1. **Discovery:** Opened via a zero-install `<1.5 MB` PWA link (`svaraganit.in`) shared by a college Enabling Unit, XRCVC/Vision Empower educator, or test-prep mock test.
2. **Eyes-Free Non-Diagnostic Onboarding:** Native HTML landmarks (`<main>`, `<nav>`) announce in `TalkBack`/`NVDA`. Zero medical/disability questions! User picks **Profile Tile** (optional 4-tap earcon PIN on shared family phones, `SV32`) and **Language (`हिन्दी + English Symbols`, `தமிழ் + English Symbols`, or `English`)**.
3. **Accessibility Preference Selection:**
   - **Audio Output Mode:** Auto-defaults to **`Screen-Reader Native Mode`** (`window.speechSynthesis` strictly OFF; zero double-speaking, `SV29`), with opt-in **`Self-Voicing + 400% High-Contrast Reflow Mode`** for low-vision users not running `TalkBack`.
   - **Workspace Mode:** **`Guided Practice Mode`** (3-stage user-adjustable scaffolding: *Worked Example / Guided Completion / Independent*) vs. **`Certified Offline Exam Slate Mode`** (zero AI, zero CAS simplification, SHA-256 audit log, `SV08`).
4. **Learning Material Input:** Opens a pre-compiled offline `.svara` pack (`<100 KB`) OR uploads a PDF page / clear photo of an algebra, DI table, DC circuit, or triangle geometry problem.
5. **3-Way Neuro-Symbolic Compilation:** Extracts prose givens (`Path A`), table grids / component-masked wire CCL Betti invariants (`Path B`), and constrained `Gemini 2.5 Flash` scene relations (`Path C`), cross-checking in `SymPy`/`Z3` (`SV20`, `SV21`).
6. **Accessible Exploration (`Screen-Reader Native` Roving Disclosure):**
   - **Problem & Verified Diagram/Table:** Learner swipes across native `<button>` nodes (*"Verified Circuit: 12 Volt Battery from Node A to C; Node A series R1 = 4 Ohm to Node B; Node B splits into 2 parallel branches: R2 = 6 Ohm and R3 = 12 Ohm merging at Node C"*), backed by optional `35 ms` stereo pan/pitch earcons (`SV25`).
   - **Structure-Folded Equation (`Maffia 2025`, `SV23`):** Deep expressions fold into named chunks (*"`[Left Reciprocal]: 1 over R_p` equals `[Sum of 2 Fractions]`"*). Tapping expands any chunk with clause-punctuated prosody (`SV24`).
7. **Multi-Step Derivation Task (Dual Echo-Safe Input):**
   - **Path 1 (Echo-Safe Vernacular Voice):** Learner activates `Speak Step` $\to$ `200 ms` post-`TalkBack` silence gate + crisp `880 Hz` ready tone $\to$ speaks *"Ek bata chhah jama ek bata barah ko jodo: teen bata barah"* $\to$ Symbol-Constrained Parser emits candidate `SvaraAST` $\to$ `<1s` Read-Back prompt (*"`1/R_p = 3/12` — Double-tap to commit, or Cancel"*).
   - **Path 2 (Non-Voice 4-Tile Eyes-Free Action Bar):** In noisy rooms (`>70 dB`), learner selects `[Apply Both Sides]`, `[Substitute Value]`, `[Combine Fractions]`, or `[Invert Both Sides]` + operand keypad (`0` mic dependency!).
8. **Feedback & Concise Acoustic Step-Diff (`Practice Mode`):**
   - Computes **Lowest Common Ancestor (`LCA`) AST Diff** and announces in `<=16` syllables (*"Right side simplified to `1 over 4`"*).
   - If the learner commits a misconception (e.g., writes `R_p = 1/4` forgetting reciprocal inversion, or adds parallel resistors `6 + 12 = 18`), `SymPy` matches `RECIPROCAL_INVERSION_OMITTED` / `PARALLEL_SERIES_CONFUSION` and issues an **Answer-Redacted Hindi/Tamil Socratic Hint** (`0.0%` answer leakage, `SV27`).
9. **Assessment (`Transfer Check` & `Exam Slate Mode`):**
   - After guided practice, presents an **unassisted isomorphic transfer item** (hints disabled) to verify schema retention (`SV28`).
   - In **`Exam Slate Mode`**, all AI/CAS hints & simplification throw `ExamModeLockError`; learner records literal steps with syntactic step-diff readback only (`SV08`).
10. **Progress & Learner-Controlled Fading:** Local mastery tracker suggests advancing `Stage 1 -> Stage 2 -> Stage 3` after 2 consecutive unassisted passes (learner can always override).
11. **Dual Export & Sharing:** 1-tap export generates (a) **Sighted-Teacher / Invigilator Print HTML/PDF** (clean `KaTeX` equations, step timestamps, hint count / SHA-256 exam-lock badge) and (b) **Accessible HTML+MathML + `MathCAT` Nemeth `.BRF` + `NIEPVD 2025` Unicode Bharati Braille** (`SV10`, `SV12`).
12. **Failure States & Offline Behaviour:**
    - *Tier-2 Disclosed Ambiguity:* If prose givens verify (`R1=4, R2=6, R3=12`) but low scan contrast causes `Pixel-vs-VLM` discordance on one branch, announces exact ambiguity and offers **Async Teacher Check** or **Explicit Tagged Assumption (`[Assumed Parallel]`)**.
    - *Tier-3 Calibrated Abstention:* Blurry/unreadable or unsupported freeform diagram plays double-low earcon and abstains cleanly (`SV22`).
    - *100% Offline Drop:* Cached `.svara` packs, structure-chunk navigation, 4-Tile Action Bar, local algebraic check (Practice) / locked Exam Slate, and exports operate **100% offline with zero network calls**.

---

## D. Feature Architecture & Strict Justification Matrix

| Category | Feature | User Problem | Mechanism & Dependencies | Competitor Overlap | Validation Criteria | Cost |
|---|---|---|---|---|---|---|
| **Essential MVP** | **F1. Canonical `SvaraAST` Structure-Chunk Explorer & Indic `स्वर-पाठ` Verbalizer** | 40+ syllable equations overflow working memory; `MathCAT` has `0` Indic languages; `speechSynthesis` collides with `TalkBack` (`SV12`, `SV23`, `SV29`). | Depth-bounded AST chunking + LCA step-diff (`<=16` syllables) + Hindi/Tamil/English clause-punctuated `aria-label`s + `<math>` MathML. | None in Hindi/Tamil w/ multi-step LCA diffs (`MathVoice` is 1-line English). | `0` double-speak events; `>=60%` syllable reduction; `100%` bracket disambiguation. | Low (`Implemented in Phase 14`) |
| **Essential MVP** | **F2. Dual Echo-Safe Step Authoring (Symbol-Constrained Voice + 4-Tile Action Bar)** | Free-form Speech-to-LaTeX has `39.7% CER` (`SV17`) & fails in noisy classrooms. | Phonetic normalizer + symbol-table JSON action grammar + `200 ms` silence gate + `<1s` Read-Back + 4-Tile non-voice fallback. | Partial (`MathVoice` `SV13`, `Phoenix` `SV14` — English single-formula only). | `>=90%` intent accuracy within 1 read-back; `100%` operability with mic unplugged. | Medium |
| **Differentiating** | **F3. 3-Way Cross-Modal Concordance Compiler (Tables, DC Circuits, Planar Geometry)** | Raw VLMs `<20%` grounding (`SV19`); `v3.0` `Z3` missed series/parallel swaps (`SV20`). | `PyMuPDF` table/prose parser (`Path A`) + CCL Wire Betti-rank $\beta_1$ / polygon check (`Path B`) + `Gemini 2.5 Flash` (`Path C`) + `SymPy`/`Z3` + 3 Confidence Tiers. | None combining Betti/prose concordance with non-visual derivation workspace. | **`0%` silent false-Tier-1 swaps** on adversarial circuits/triangles; `>=88%` precision on Tier-1. | Medium (`Core verifier implemented in Phase 14`) |
| **Differentiating** | **F4. `SymPy` Buggy-Rule Engine & Answer-Redacted 3-Stage Guidance Fading** | Tutors leak answers or miss misconceptions (`SV27`, `SV28`). | Deterministic `SymPy` equivalence + domain perturbation rules + programmatic answer-token scrubber + bilingual hint templates/LLM. | None in accessible BLV math (`Khanmigo` leaks/chats; `Photomath` shows full steps). | **`0.0%` answer-token leakage** across all hint turns; `>=85%` buggy-rule F1. | Low-Medium (`Implemented in Phase 14`) |
| **Differentiating** | **F5. Certified Offline Zero-AI Exam Slate Mode (`DEPwD`/`XRCVC` Compliant)** | AI tools are banned in CBSE/CUET/SSC/IBPS exams (`SV08`, `SV09`). | Hard-locked state machine disabling LLM/CAS hints & simplification; syntactic AST diff only + SHA-256 tamper-evident step log. | **Zero verified overlap** across AI math tutors & `MathVoice`. | `100%` rejection of hint/AI calls (`ExamModeLockError`); offline execution in `<10 ms`. | Low (`Implemented in Phase 14`) |
| **Supporting** | **F6. Dual Sighted-Teacher Print HTML/PDF + `MathCAT` Nemeth & `NIEPVD` Bharati Braille** | Mainstream teachers can't read Braille (`SV11`); DIY `.BRF` is error-prone. | Print-ready `KaTeX`/HTML report + `MathCAT` Nemeth/UEB + `NIEPVD 2025` Unicode Bharati Braille (`U+2800–U+283F`). | Partial (`Access8Math` HTML; `MathCAT` 1-line Braille). | Valid Unicode Braille + clean printable step table in `<500 ms`. | Low (`Bharati/HTML exporter implemented in Phase 14`) |
| **Later Expansion** | **L1.** Marathi/Kannada/Bengali spoken-math packs · **L2.** Ray Optics & Chemistry specialized detectors · **L3.** LTI 1.3 LMS integration & multi-line Braille (`Monarch`) HID. | Post-GHCI commercial expansion once core 4-domain product is validated in classrooms. | — | — | Phase 2–3 milestones. | Deferred |
| **REMOVED from `v3.0`** | **X1.** Autonomous Ray Optics `Z3` claim · **X2.** `window.speechSynthesis` under `TalkBack` · **X3.** Mobile `ARIA TreeGrid` · **X4.** Hold-to-speak gesture · **X5.** DIY 1-day Nemeth serializer · **X6.** `Codemantra` pitch. | Falsified during forensic audit (`FA-01` to `FA-07`). | — | — | **Permanently removed.** | Saved ~7 days of wasted sprint risk |

---

## E. Central Technical Innovation (Exact Data Flow & Engineering Boundary)

1. **Inputs:** (a) Untagged STEM PDF/image problem + prose (`Compile Phase`), and (b) Learner vernacular voice utterance or 4-Tile structural action (`Solve Phase`).
2. **GenAI's Exact Bounded Responsibilities (Where Probabilistic Models Are Essential):**
   - *Compile Phase:* `Gemini 2.5 Flash` extracts structured prose givens (`Path A`) and proposes label-to-node graph bindings on numbered Set-of-Mark anchors (`Path C`).
   - *Practice Solve Phase:* Multilingual ASR + constrained LLM maps colloquial code-mixed Hindi/Tamil speech (*"dono side ko ulta karo"*) into a typed `ASTIntent` JSON over active problem symbols, and naturalizes multi-clause bilingual Socratic hints from **answer-redacted** diagnostic structs.
3. **Deterministic Symbolic & Algorithmic Responsibilities (Zero Hallucination):**
   - **3-Way Concordance & Betti-Rank Gate:** Computes component-masked wire graph cyclomatic rank $\beta_1 = |E| - |V| + c$ (`SINA` `SV20`), polygon/table invariants, and `Prose <-> Pixel <-> VLM` set equality — downgrading any mismatch to `TIER_2` or `TIER_3`.
   - **Canonical `SvaraAST` Engine:** Executes AST mutations, computes exact **LCA Step-Diffs**, generates deterministic **Indic `स्वर-पाठ` strings**, checks `SymPy` rational/algebraic equivalence, matches **domain Buggy Rules**, scrubs final answer values/expressions out of hint prompts, and enforces the **`Exam Slate` cryptographic lock**.
4. **Learner Feedback Incorporation:** `<1s` Read-Back Gate lets learners reject ASR misparses *before* step logging (never penalizing accent/ASR errors as math misconceptions!), while `TIER_2` flags route uncertain textbook figures to 1-click teacher confirmation that updates the institutional `.svara` pack for the entire class.

---

## F. Evidence-Based Defensibility (No Fake Moats)

- **What Competitors Could Replicate Quickly:** `MathVoice` could add basic `SymPy` equivalence for English algebra in ~8–10 weeks; `OpenAI`/`Google` will steadily improve general VLM OCR. We claim **zero foundation-model moat**.
- **Where Real, Compounding Differentiation Lives:**
  1. **Practice-to-Exam Continuity Lock (`SV08`, `SV09`):** Once a student builds muscle memory solving daily homework on `SvaraGanit`'s structure-folded slate, using the **exact same DEPwD/XRCVC-compliant Locked Offline Exam Slate** in mock tests and school exams creates powerful institutional switching costs for test-prep platforms and universities.
  2. **Indic Screen-Reader Math Verbalization & Code-Mixed Intent Corpus:** Filling `MathCAT`'s complete absence in Hindi, Tamil, Marathi, and Kannada (`SV12`) while collecting real `(Indic Spoken Math, Active AST -> Verified Intent)` pairs (`SV17`).
  3. **Verified Indian Curriculum & Mock-Test `.svara` + `EPUB3` Repository:** Teacher-confirmed `TIER_2 -> TIER_1` schematics across NCERT, SCERT, and CUET/IBPS/SSC item banks compound into zero-marginal-cost institutional libraries.
