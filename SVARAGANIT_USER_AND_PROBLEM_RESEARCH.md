# SVARAGANIT — PHASE TWO: DEEP USER & PROBLEM RESEARCH

> **Deliverable:** `SVARAGANIT_USER_AND_PROBLEM_RESEARCH.md`  
> **Track Alignment:** GHCI 27 Track 2 — *Accessible Learning* (`SV01`)  
> **Source Ledger:** [SVARAGANIT_SOURCE_REGISTER.csv](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/SVARAGANIT_SOURCE_REGISTER.csv)

---

## 1. Epistemic Discipline: Separating Verified Evidence from Hypotheses

Per Section 5 & Section 20 operating rules, no interviews, surveys, or learner quotes are fabricated. Every claim below is tagged by its exact epistemic tier:
- **`[LEARNER-EVIDENCE]`**: Published first-person testimonies or empirical usability studies with disabled learners (`SV06`, `SV07`, `SV12`, `SV22`, `SV23`, `SV26`).
- **`[TEACHER-EVIDENCE]`**: Documented educator observations from Indian inclusive/blind schools (`SV05`, `SV06`, `SV11`).
- **`[INSTITUTIONAL/GOVT-DATA]`**: Official UDISE+, NIEPVD, CBSE, Supreme Court, NTA, Vidhi, or ASER statistics (`SV03`, `SV04`, `SV08`, `SV09`, `SV10`, `SV32`).
- **`[ACADEMIC-FINDING]`**: Peer-reviewed empirical findings (`SV17`–`SV28`).
- **`[HYPOTHESIS-TO-VALIDATE]`**: Testable product adoption hypotheses requiring direct field verification (`Validation Plan V4`).

---

## 2. Comparative Investigation of Candidate Learner Populations

Rather than assuming `SvaraGanit` must serve all populations simultaneously, we evaluated seven candidate learner groups across frequency, workaround cost, existing tech adequacy, and realistic solvability:

| Learner Population | Core Barrier | Frequency & Consequence in India | Existing Workaround & Cost | Should `SvaraGanit v4` Target Initially? |
|---|---|---|---|---|
| **1. Blind Learners (Grades 8–12 & RPwD Competitive Exam Aspirants)** | Cannot read untagged textbook STEM figures/tables (`SV04`) OR write/manipulate multi-step algebraic/quantitative derivations without a Taylor Frame or human scribe (`SV05`, `SV06`, `SV11`). | **Daily** (every homework/mock-test problem). Causes near-total STEM dropout after Grade 7 (`SV05`) and blocks 1% VI government job quota (`SV09`). | Physical **Taylor Frame** (loses intermediate steps; unreadable by mainstream teachers, `SV06`, `SV11`) or **Human Scribe** (candidate pays own cost in IBPS/SSC, `268`; loss of privacy/control, `SV07`). | **YES — PRIMARY INITIAL SEGMENT (Co-equal w/ Low-Vision Screen-Reader Users)** |
| **2. Low-Vision Learners (`<6/60` / Print-Disabled)** | Severe visual fatigue at 300%–400% zoom on raster PDFs; lose global equation structure when zoomed into a single numerator. | **Daily** across secondary STEM and CBT exams (`IBPS`/`SSC` offer magnified font *only* if candidate forfeits a scribe! `268`). | Pinch-zooming blurred PDF scans + switching back and forth to paper with thick felt pens. | **YES — CO-PRIMARY INITIAL SEGMENT** (Served natively by 400% vector reflow + Self-Voicing AST chunks) |
| **3. Learners Facing Indian Language STEM Barriers (Within BLV Segment)** | `MathCAT` & `MathVoice` support **zero Indian languages** (`SV12`, `SV13`), while `95.5%` of State SCERT PDFs fail screen readers (`SV04`). | **Every lesson** for Hindi, Marathi, Tamil, Kannada medium VI students (`Siddhi Dalvi` case, `SV06`). | Family member reads Hindi/Tamil textbook aloud; English-only AT forces premature language switch. | **YES — INTERSECTIONAL CORE (`BLV + Hindi/Tamil/English`)** |
| **4. Learners Requiring Alternative Input (Severe Dysgraphia / Upper-Limb Motor)** | Cannot handwrite fast enough for multi-step math derivations (`Phoenix`, `SV14`). | Daily math/physics homework & board exams (`CBSE` permits computer/scribe, `SV08`). | Dictating to parent/scribe or slow mouse clicking in Word Equation Editor. | **SECONDARY BENEFICIARY** (Benefits naturally from Voice + 4-Tile Action Bar; no extra bloat) |
| **5. Dyslexia / General Print-Decoding Barriers (Sighted)** | Slow phonological decoding of dense prose word problems (`~8.6%–11.2%` Indian prevalence, `AL19`). | Daily reading tasks across all subjects. | `Microsoft Immersive Reader`, `Read&Write`, OS Select-to-Speak (already mature & free for prose!). | **NO (Exclude as Primary)** — Prose TTS is well-served; pretending to solve dyslexia dilutes non-visual STEM focus |
| **6. Dyscalculia (Sighted Magnitude Impairment)** | Impaired approximate number sense requiring visual Concrete-Representational-Abstract (`CRA`) manipulatives (`AL19`). | Daily arithmetic/number-sense tasks. | Remedial special educators, visual number lines/blocks. | **NO (Exclude from `SvaraGanit`)** — Visual `CRA` manipulatives conflict directly with eyes-free BLV design |
| **7. d/Deaf & Hard-of-Hearing (DHH) Learners** | Visual split-attention on captioned STEM videos; `<400` ISL interpreters (`AL20`). | Video lectures. | Captions, visual notes. | **NO (Separate Product Space)** — Audio-first `SvaraGanit` does not address DHH visual split-attention |

---

## 3. Deep Ethnographic & Institutional Synthesis of the Selected Primary Segment

### 3.1 Educational Context & The "Two-Cliff" Reality in India
1. **Cliff 1 — Secondary School Transition (Grades 8–10):**
   - **`[INSTITUTIONAL/GOVT-DATA]`** UDISE+ 2024–25 (`SV03`) documents that CwSN enrollment plunges sixfold between elementary and higher secondary school, with girls 25% underrepresented.
   - **`[ACADEMIC-FINDING]` & `[TEACHER-EVIDENCE]`** IIIT-Bangalore CAGS and Vision Empower (`SV05`) found across 100+ interviews that blind children in India routinely drop Math and Science after Grade 7/8 — not from cognitive inability, but because secondary algebra, geometry, electricity circuits, and multi-column tables break tactile arithmetic tools.
   - **`[INSTITUTIONAL/GOVT-DATA]`** Vidhi's audit (`SV04`) quantified why digital textbooks fail to bridge this gap: **63.6% of NCERT e-textbook chapters** and **95.5% of Tamil Nadu & Telangana SCERT chapters** on DIKSHA fail screen-reader access, and **52.6% of 907 NCERT learning activities** are completely unusable with a screen reader.
2. **Cliff 2 — High-Stakes Board & Competitive Public Exams (`CBSE`, `CUET`, `SSC`, `IBPS`, `UPSC`):**
   - **`[INSTITUTIONAL/GOVT-DATA]`** Under Section 34 of India's RPwD Act 2016, 4% of government posts (1% specifically for blindness and low vision) are reserved. Yet IBPS, SSC, and CUET exams include mandatory **Quantitative Aptitude and Data Interpretation (tables, bar/line charts, multi-step ratios/equations)**.
   - **`[INSTITUTIONAL/GOVT-DATA]`** Official IBPS 2025 CRP notifications (`268`) reveal a cruel Catch-22: candidates must arrange their **own scribe at their own cost** under strict qualification policing (if a scribe's qualification or conduct is challenged, **both candidate and scribe are disqualified**!), *AND* if a low-vision candidate opts for magnified font on screen, **they are barred from using a scribe** — meaning they must calculate multi-step Quant/DI problems solo!
   - **`[INSTITUTIONAL/GOVT-DATA]`** Between December 2024 and November 30, 2026 (`Yash Dodani v. Union of India`, `Hoor Anisbhai Jinwala v. NTA`, `SV09`), the **Supreme Court of India and Delhi High Court** repeatedly ordered national exam bodies and universities to operationalize **screen-reader computer-based examination and practice infrastructure** so visually impaired candidates are no longer forced into scribe dependency.

### 3.2 How Learners Currently Work — And Why Current Workarounds Fail
- **Workaround 1: The Physical Taylor Frame & Abacus (`[LEARNER-EVIDENCE]`, `[TEACHER-EVIDENCE]` `SV06`, `SV11`):**
  - Indian blind schools rely on the **Taylor Frame** (an aluminum pegboard with octagonal metal types). As Vision Empower & XRCVC's `MathPad` study (`SV11`) and XRCVC student Shlok (`SV06`) explicitly report:
    1. **Ephemeral state:** To compute step 3 or start the next sum, pegs must be pulled out — **erasing all intermediate steps** so neither the student nor the teacher can review where a sign or fraction mistake occurred.
    2. **Ceiling at secondary algebra/science:** Cumbersome for nested fractions, systems of equations, or resistor network reductions.
    3. **Zero mainstream teacher readability:** Mainstream sighted math teachers (40+ students/class) cannot read Taylor Frames or Nemeth/Bharati Braille slates (`SV11`).
- **Workaround 2: Human Scribes / Family Readers (`[LEARNER-EVIDENCE]` `SV07`, `[INSTITUTIONAL/GOVT-DATA]` `268`):**
  - Unavailable at 10 PM during independent study; financially and logistically stressful before exams; strips personal ownership (*"writing through a computer gives you full control. You are responsible for every word you write"* — Farees Rafiq, VI CBSE Class 10 student, `SV07`).
- **Workaround 3: Desktop `NVDA + MathCAT + Notepad/LaTeX` (`[LEARNER-EVIDENCE]` `SV12`, `SV15`):**
  - Works *only* for elite English-medium students who own a Windows laptop, know raw LaTeX syntax (`\frac{-b \pm \sqrt{...}}{2a}`), and already have pre-remediated MathML textbooks. Fails completely for:
    1. **Hindi, Tamil, Marathi, or Kannada learners** (`MathCAT` supports **0 Indian languages**, `SV12`);
    2. **Smartphone-primary learners** (`ASER 2024`: 89.1% household Android smartphone access vs. rare laptop ownership in low-income households; only 26.9% of rural girls own a personal phone, `SV32`);
    3. **Multi-step editing & diagrams** (navigating raw LaTeX character strings to edit one denominator overloads working memory, `SV13`, `SV15`; untagged PDF circuits/tables announce `"Graphic"`, `SV04`).

---

## 4. Mandatory User-Value Assessment (Selected Segment: Indian BLV Secondary & Quant Exam Learners)

| Mandatory Question | Evidence-Backed Answer |
|---|---|
| **1. What is the single most important problem?** | **Lack of a non-visual "paper-and-pencil" STEM workspace** that both makes untagged Indian STEM problems/tables/diagrams structurally intelligible *and* lets the learner author, inspect, and verify multi-step derivations independently without a scribe (`SV04`, `SV05`, `SV06`, `SV13`). |
| **2. How frequently does it occur?** | **10–30 times per day** — on every single algebra, mensuration, physics numerical, or Data Interpretation problem assigned in school homework or competitive exam practice. |
| **3. What does the learner currently do?** | Drops Math/Science after Grade 7 (`SV05`), uses a Taylor Frame that erases steps (`SV11`), memorizes intermediate numbers mentally until working memory collapses (`SV23`), or waits for a sighted sibling/scribe (`SV07`). |
| **4. What is the cost of the existing workaround?** | **Permanent exclusion from STEM degrees and careers**, disqualification risk/out-of-pocket scribe costs in IBPS/SSC exams (`268`), or ₹1.5L–₹3.0L hardware costs for imported Braille notetakers (`Orbit`/`BrailleNote`). |
| **5. What outcome meaningfully improves their life?** | Solving a 4–6 step Hindi/Tamil/English algebra, circuit, geometry, or DI table problem solo on a standard Android phone (`TalkBack`) or school laptop (`NVDA`), catching their own misconception during practice, and submitting clean printable math work to a sighted teacher or exam portal (`SV06`, `SV07`). |
| **6. Would they actually use the proposed product?** | **`[LEARNER-EVIDENCE]` Strong positive precedent** when digital step-writing removes Taylor-frame friction (`Shlok` & `Siddhi Dalvi` at XRCVC, `SV06`; `Ashwin Rajesh` on `MathCAT`, `SV12`) — **provided** it works seamlessly with their existing `TalkBack`/`NVDA` gestures and ₹0 learner cost. |
| **7. What would prevent adoption?** | (a) Forcing learners to install a 200 MB app on a shared 3 GB phone (`SV32`); (b) Paid learner subscriptions; (c) Requiring English LaTeX syntax knowledge (`SV15`); (d) School/exam-board distrust if AI hints cannot be locked off during assessments (`SV08`). |
| **8. What would make them abandon it immediately?** | **(1) Double-speaking collision** with `TalkBack`/`NVDA` (`SV29`); **(2) Silent diagram hallucinations** that cause them to get homework wrong despite valid reasoning (`SV19`, `SV22`); **(3) High ASR error rates** in noisy rooms with no non-voice fallback (`SV17`); **(4) Verbose 100-word AI chatter** on every step (`SV22`). |

---

## 5. Validation Protocol for Unconfirmed User Assumptions

Because direct primary interviews with K–12 minors were not conducted inside this computational workspace (`[HYPOTHESIS-TO-VALIDATE]`), [SVARAGANIT_VALIDATION_AND_BENCHMARKING_PLAN_V4.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/SVARAGANIT_VALIDATION_AND_BENCHMARKING_PLAN_V4.md) establishes a strict **IRB/ethics-aligned validation protocol** beginning with consenting **adult BLV university students, XRCVC/I-Stem community members, and SSC/IBPS PwD aspirants** before any K–12 school pilot.
