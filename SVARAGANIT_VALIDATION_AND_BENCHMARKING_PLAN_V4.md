# SVARAGANIT v4.0 — PHASE TEN: VALIDATION & BENCHMARKING PLAN

> **Deliverable:** `SVARAGANIT_VALIDATION_AND_BENCHMARKING_PLAN_V4.md`  
> **Supersedes:** [GHCI27_ACCESSIBLE_LEARNING_EVALUATION_PLAN.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_EVALUATION_PLAN.md) (`v3.0`)  
> **Core Principle:** Never equate technical output with conceptual learning, and never conflate an engineering target with a completed user study (`Section 13`).

---

## 1. Epistemic Classification of Every Metric

Per Section 13 ("Evaluation honesty"), every claim and number across `SvaraGanit v4.0` is strictly tagged with one of six labels:
1. **`[RESEARCH-EXPECTED]`**: Established in peer-reviewed external studies (`SV17`–`SV28`).
2. **`[INTERNALLY-TESTED]`**: Executed and verified locally on `svaraganit_v4/` in `Phase 14` (`pytest` results in [SVARAGANIT_IMPLEMENTATION_AND_CHANGELOG.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/SVARAGANIT_IMPLEMENTATION_AND_CHANGELOG.md)).
3. **`[ENGINEERING-TARGET]`**: Quantitative threshold required before Jan 3, 2027 Round 2 release; **not yet claimed on full 90-item corpus**.
4. **`[CONTROLLED-EXPERIMENT]`**: Planned screen-curtain crossover evaluation protocol.
5. **`[ACTUAL-USER-STUDY]`**: Planned adult BLV screen-reader participant evaluation (**0 participants run to date — explicitly disclosed**).
6. **`[INDEPENDENTLY-VALIDATED]`**: External institutional/school trial (scheduled post-hackathon Q1–Q2 2027).

---

## 2. Appropriate Baselines & Justification

We compare `SvaraGanit v4.0` against **four realistic workflows** actually available to Indian BLV learners today:
- **`B1` (Status-Quo Digital Baseline):** Raw NCERT / TN SCERT / IBPS PDF opened in Android `TalkBack` or Windows `NVDA` (`SV04`). *Why appropriate:* Exact experience of 95%+ of smartphone/laptop learners today.
- **`B2` (Best-in-Class Read+Edit Assistive Stack):** Clean MathML in `NVDA + MathCAT` (`SV12`) paired with `MathVoice` (`SV13`) or `Benetech Mathshare` (`SV33`). *Why appropriate:* Tests whether stitching the strongest existing Western AT tools suffices for multi-step Hindi/Tamil/English derivations and diagrams.
- **`B3` (Frontier Multimodal VLM Assistant):** `Gemini 2.5 Flash` / `GPT-4o` camera chat (`Be My AI` / `Gemini Guided Learning` workflow, `SV19`, `SV22`). *Why appropriate:* Tests whether raw GenAI solves the problem without neuro-symbolic concordance or AST step-diffing.
- **`B4` (Human Scribe / Taylor Frame Reference):** Sighted reader reading the problem aloud while learner dictates steps (`SV06`, `SV08`). *Why appropriate:* Gold-standard human accommodation benchmark for time-to-complete and independence parity.

---

## 3. Technical Component Benchmark (`SvaraBench-v4` — 90 Held-Out Real Items)

- **Dataset Composition (Real Public Courseware, Strictly Split `30 Dev / 90 Held-Out Test`):**
  - `30` **NCERT Class 9–10 Hindi** (*Ganit*: Linear & Quadratic Equations, Triangles; *Vigyan*: Ch. 11 DC Series-Parallel Circuits).
  - `30` **Tamil Nadu SCERT Class 9–10 Tamil** (*Kanitham* & *Ariviyal*: matching algebra, mensuration/geometry, circuits).
  - `30` **CUET-UG / IBPS / SSC Bilingual Quant & Data Interpretation** (multi-header tables, bar/line charts, 4-step ratio/equation problems).

| Component Metric | Exact Measurement Definition | Current Verified Status (`Phase 14`) | Round 2 `N=90` Go/No-Go Target | Failure Criterion (Abort/Descope) |
|---|---|---|---|---|
| **T1. Diagram/Table Tier-1 Precision & False-Acceptance Rate** | Precision, Recall, F1 of `TIER_1_VERIFIED` graphs; **False-Acceptance Rate (`FAR`)** = % of topologically wrong VLM graphs falsely stamped `TIER_1` | **`[INTERNALLY-TESTED]`** Adversarial series-vs-parallel Betti swap `FAR = 0.0%` on unit suite | **`[ENGINEERING-TARGET]`** Tier-1 Precision `>= 94%`, Recall `>= 75%`, **`FAR <= 2.0%`**, Abstention/Tier-2 `15%–25%` | `FAR > 5.0%` (unsafe silent hallucination) |
| **T2. Vernacular Spoken-Math Intent Exact Match** | % of Hindi, Hinglish, Tamil, Tanglish, & English step utterances yielding `SymPy`-equivalent `ASTIntent` (1st pass & post-Read-Back) | **`[INTERNALLY-TESTED]`** Deterministic normalizer + symbol-table guard passes `100%` of core unit cases & rejects out-of-table symbols | **`[ENGINEERING-TARGET]`** `>= 88%` 1st-pass, `>= 95%` within 1 Read-Back across 240 recorded noisy/clean clips | `< 80%` post-Read-Back accuracy |
| **T3. Buggy-Rule Precision/Recall & Answer Leakage** | Macro-F1 across 18 algebraic/circuit misconceptions; **Leakage Rate** = % of hints containing target numeric/symbolic solution | **`[INTERNALLY-TESTED]`** Core rules + adversarial scrubber verified **`0.0%` answer leakage** | **`[ENGINEERING-TARGET]`** Misconception Macro-F1 `>= 85%`; **Answer Leakage = `0.0%`** | Answer leakage `> 0.5%` |
| **T4. Auditory Cognitive Load & Latency** | Mean syllables per step-diff; `TalkBack` double-speak count; p50/p95 local AST diff latency & `.svara` pack size | **`[INTERNALLY-TESTED]`** Step-diff `<= 16` syllables; `0` `speechSynthesis` calls in SR mode; local p95 `< 2 ms`; 1-problem `.svara` `< 1 KB` gzipped | **`[ENGINEERING-TARGET]`** `>= 60%` syllable reduction vs. `B2`/`B3`; online step p95 `< 1,200 ms` | Double-speaking `> 0` or online p95 `> 2,500 ms` |

---

## 4. Mandatory Five-Way Ablation Study

To prove every subsystem in `SvaraGanit v4.0` contributes measurable value rather than ornamental complexity, we run five controlled ablations on the 90 held-out items:
1. **`Full v4` minus `Path B Betti/Grid & Path A Prose Concordance` (`v3.0` baseline `Z3` check):** Measures exact spike in **False-Acceptance Rate (`FAR`)** on swapped series/parallel circuits and mislabeled triangle sides.
2. **`Full v4` minus `Symbol-Table Guard & Phonetic Normalizer` (Raw 1-shot Speech-to-LaTeX, `SV17`):** Measures exact spike in variable/homophone CER on Hinglish & Tanglish audio.
3. **`Full v4` minus `Structure-Chunk Folding & LCA Step-Diff` (Full-equation readout):** Measures exact increase in syllables per turn and bracket-grouping errors (`SV23`, `SV24`).
4. **`Full v4` minus `SymPy Buggy-Rule & Answer Scrubber` (Raw Socratic LLM prompt, `SV27`):** Measures exact answer-leakage % and misconception remediation drop.
5. **`Full v4` Voice-Only (4-Tile Action Bar Disabled) under `70 dB` Classroom Babble Noise:** Measures task-completion drop when non-voice fallback is removed.

---

## 5. Separated Human Accessibility vs. Conceptual Learning Experimental Protocol

### 5.1 Participant Selection, Ethics & Sample-Size Realism (`[ACTUAL-USER-STUDY]` Protocol)
- **Why Adult BLV Learners First:** Round 2 (`Dec 17 – Jan 3`) coincides with Indian school winter break, and testing unvalidated AI tools on K–12 minors without institutional ethics clearance is irresponsible. We recruit **$N = 8\text{–}10$ consenting adult BLV university students & SSC/IBPS/CUET aspirants** (`18+` years, daily `TalkBack` or `NVDA` users, fluent in Hindi or Tamil + basic English) via college Enabling Units and XRCVC/I-Stem alumni networks, compensated fairly for transport/data without performance-contingent pressure. *(Any sighted `Screen-Curtain` engineering testers are logged in a strictly separate `[CONTROLLED-EXPERIMENT]` table and **never pooled** with lived-experience BLV participants.)*
- **Statistical Power & Honest Limitations:** At $N = 8\text{–}10$ in a within-subjects counterbalanced crossover design ($2 \times 2$ AB/BA Latin square), a Wilcoxon signed-rank test / paired permutation test detects large practical effects ($d_z \ge 1.0$, e.g., `15% -> 80%` independent completion) at $\alpha = 0.05$, `80%` power, **but cannot detect small pedagogical differences ($d < 0.4$) or long-term board-exam retention**. This statistical ceiling will be stated explicitly on our slides.

### 5.2 Strictly Separated Measurement Tracks
1. **Track A — Pure Accessibility & Independence Testing (`Exam Slate Mode`, Zero AI Hints):**
   - *Task:* Read 2 multi-header DI tables/circuits and write 3-step derivations solo in `B1` (`PDF + TalkBack`), `B2` (`MathCAT/MathVoice` where supported), and `SvaraGanit Exam Slate`.
   - *Metrics:* **Independent Scribe-Free Completion Rate (%)**, **Time-on-Task (sec)**, **Notation/Navigation Error Rate**, and **Raw NASA-TLX Workload Score**.
2. **Track B — Conceptual Learning & Unassisted Transfer Testing (`Guided Practice -> Unassisted Post-Test`):**
   - *Pre-Test (10 min):* 3 baseline problems (unassisted).
   - *Intervention (25 min, Counterbalanced):* Topic Set X studied with **`B3` (Frontier VLM Chat)** vs. Matched Topic Set Y studied with **`SvaraGanit v4` (`Stage 1 -> Stage 2` Faded Guidance)**.
   - *Immediate Unassisted Post-Test & Near-Transfer Test (20 min):* **4 novel problems (`2` isomorphic, `2` structural transfer) solved in `Exam Slate Mode` with ALL AI hints and `SymPy` feedback OFF.**
   - *48-Hour Delayed Retention Check:* 2 unassisted problems via phone PWA 48 hours later.
   - *Failure Criterion:* If `SvaraGanit` improves assisted speed during practice *but shows zero gain over `B3` on the unassisted post-test*, we must report **Accessibility Verified, Pedagogical Advantage Unproven**.
