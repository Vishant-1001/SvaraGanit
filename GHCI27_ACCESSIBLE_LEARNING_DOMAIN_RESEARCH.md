# GHCI 27 Hackathon (Track 2) — Accessible Learning Domain Research

> **Document ID:** `GHCI27_ACCESSIBLE_LEARNING_DOMAIN_RESEARCH.md`  
> **Track Scope:** Strictly Track 2 — *Accessible Learning* (`Human-Centered AI: Solving for Scale, Solving for All`)  
> **Cross-References:** [GHCI27_ACCESSIBLE_LEARNING_SOURCE_REGISTER.csv](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_SOURCE_REGISTER.csv) · [GHCI27_ACCESSIBLE_LEARNING_SCIENCE_REVIEW.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_SCIENCE_REVIEW.md) · [GHCI27_ACCESSIBLE_LEARNING_WHITESPACE_ANALYSIS.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_WHITESPACE_ANALYSIS.md)

---

## 1. Official Track 2 Problem Statement Verification

Inspected directly from the official [MyCareernet Problem Statements Document](https://mycareernet.co/events/ghci-27-hackathon-problem-statements/) (`AL01`) and [GHCI 27 Contest Portal](https://mycareernet.co/mycareernet/contests/AnitaB-org-India-GHCI-27-Hackathon-Human-Cen-324) (`AL02`):

| Requirement Type | Exact Verified Specification | Verification Status |
|---|---|---|
| **Mandatory Core Tech** | Generative AI must be a core technical component of the solution (`AL01`, `AL02`). | Verified |
| **Mandatory Strong-Entry Standard** | 1. Name **one specific learner group** and **one real barrier**;<br>2. Test on **real course material in at least one Indian language** besides English;<br>3. Demonstrate a **measurable before-and-after** on comprehension or access (`AL01`). | Verified |
| **Suggested Capabilities (Non-Mandatory Examples)** | Textbook/lecture/paper reading-level & language adaptation; TTS/STT/multilingual aids for visual/hearing/reading disabilities; low-end phone/offline personalized tutor; worked examples/summaries/practice/visuals (`AL01`). | Verified as illustrative, not prescriptive |
| **Submission & Timeline** | Reg deadline: **Dec 10, 2026 (1:29 PM IST)** · Round 1 Idea: **Dec 11–13, 2026** (≤500 words portal text, no PDF) · Shortlist: **Dec 16, 2026** · Round 2 Prototype: **Dec 17, 2026 – Jan 3, 2027** (PPT + 3–5 min MP4 ≤100 MB + GitHub link) · Finale: **Jan 20, 2027** at KTPO, Bengaluru (`AL02`). Team: 1–4 members, ≥1 woman mandatory, 0–12 yrs experience. | Verified |
| **Judging Weights** | Six official criteria (*Problem Understanding, Innovation, Effective Use of GenAI, Technical Feasibility, Human-Centered Design, Impact & Scalability*). Exact numeric weights per criterion: **I cannot confirm this** (unpublished publicly on `AL01`/`AL02`). | Explicitly logged |

### Core Conceptual Distinction Guiding This Investigation
1. **Availability $\neq$ Understandability:** Exporting an NCERT PDF as raw Unicode text makes characters *available* to TalkBack, yet a 6-column table read top-to-bottom or an unparsed LaTeX string remains *unintelligible* (`AL04`).
2. **Understandability $\neq$ Learning:** Having `Photomath` or `Be My AI` read out a completed solution makes an answer *understandable* momentarily, yet bypasses active schema construction and leaves the student unable to solve the next problem (`AL16`).
3. **Accessibility $\neq$ Educational Outcome:** True accessible learning requires **independent, active manipulation, error recovery, and conceptual transfer** at parity with privileged peers (`AL08`, `AL12`).

---

## 2. Systematic Investigation Across Six Underserved Learner Populations

Per **UDISE+ 2024–25** (`AL03`), India records **2,149,258 Children with Special Needs (CwSN)** enrolled across schools — just **0.87%** of 246.9M students against an estimated 2%–3% disability prevalence (~77% unreached or unidentified), and **Higher Secondary CwSN enrollment collapses to barely one-sixth of Elementary enrollment**, with girls 25% underrepresented at secondary level. Below, we examine all six populations independently.

---

### Population A: Learners with Visual Disabilities (Blind & Low-Vision — BLV)

- **Scale & Indian Reality:** India has the world's largest visually impaired population (~5M blind, ~30M+ moderate-to-severe visual impairment). Ethnographic research by **IIIT-Bangalore CAGS and Vision Empower** (`AL05`) proves that **hardly any visually impaired student in India pursues Mathematics and Science beyond Grade 7 or Grade 8**. Later, under the **RPwD Act 2016 (4% government job quota, 1% reserved for visual impairment)**, tens of thousands of blind youth face mandatory Quantitative Aptitude, Data Interpretation, and Science sections in **CUET, SSC, and IBPS Banking** exams without accessible study or scratchpad tools (`AL12`).
- **Quantified Content Failure:** The **Vidhi Centre for Legal Policy audit** (`AL04`) found **63.6% of NCERT e-textbook chapters** and **95.5% of Tamil Nadu & Telangana SCERT chapters** on DIKSHA are partially or completely inaccessible to screen readers, with **52.6% of 907 NCERT learning activities completely inaccessible**. In empirical surveys of Indian VI STEM learners (`AL06`, 2026), **78% cannot decipher graphs, diagrams, and symbolic notation**, and **58% struggle with screen-reader textbook incompatibility**.
- **Where Current Tech Fails Structurally:**
  1. **2D Spatial Diagrams:** Screen readers (`TalkBack`, `NVDA`) announce `"Graphic"`. Multimodal LLMs (`Be My AI`, `GPT-4o`, `Gemini`) suffer **<20% fine-grained spatial bounding-box grounding** on mathematical diagrams (`ICLR 2026 Math Blind`, `AL10`) and flood serial auditory memory with verbose sighted-centric prose (`ACM UIST 2026 Sighted by Default`, `AL09`).
  2. **Multi-Step Algebraic & Scientific Authoring ("The Missing Scratchpad"):** `MathCAT` converts single-line MathML to English speech/Nemeth Braille in ~2ms, **but explicitly excludes multi-step derivations and tabular structures** (`ICCHP 2026`, `AL11`) and lacks Indian regional-language math prosody. Sighted students offload intermediate steps onto paper; blind students without \$3,000 refreshable Braille displays must hold 30+ symbols in working memory (`Maffia et al., 2025`, `AL08`) or dictate to a human scribe (`AL12`).

---

### Population B: Learners with Hearing Disabilities (d/Deaf & Hard-of-Hearing — DHH)

- **Scale & Indian Reality:** ~6.3 million Indians experience significant hearing loss, served by only **387 specialized deaf schools** and **<400 certified Indian Sign Language (ISL) interpreters** nationwide (`AL20`). While **ISLRTC** launched a 3,189-video digital repository and 10,000+ term ISL dictionary (+100 STEM terms in Sep 2025, `AL20`), secondary and higher STEM remain overwhelmingly un-interpreted.
- **Where Current Tech Fails Structurally:**
  1. **Visual Split-Attention Overload in Video Lectures:** Hearing learners watch a diagram while listening to speech simultaneously (dual-channel processing). DHH learners watching captioned `NPTEL`/`SWAYAM`/`YouTube` lectures must split visual gaze between bottom-screen captions and top-screen equations/diagrams (`arXiv:2410.00196`, `AL20`), missing **deictic references** (*"this resistor"*, *"cancels here"*).
  2. **Written Language as L2 & Broken AI Sign Avatars:** ISL is an independent natural language with spatial/topic-comment grammar (`AL20`); fast 160-WPM verbatim English/Hindi captions cause severe reading overload, while continuous neural text-to-ISL translation remains unready for classroom deployment (`BLEU-4 = 8.58` on `iSign`, `WSLP 2025`, `AL20`).

---

### Population C: Learners with Cognitive & Specific Learning Disabilities (SLD: Dyslexia, Dyscalculia, Dysgraphia, ADHD)

- **Scale & Indian Reality:** Meta-analytic clinical evidence (`PMC10159575`, `AL19`) shows **~8% (range 3%–16.5%)** of Indian school-age children have Specific Learning Disorders (**dyslexia ~8.6%–11.2%**, **dyscalculia ~7.1%–10.5%**, **dysgraphia ~7.4%–12.5%**), and a 2026 Bengaluru pediatric study (`AL19`) found **nearly two-thirds of children with ADHD have co-occurring SLD**. Virtually **zero standardized adult SLD diagnostic tools** exist in India (`AL19`), leaving millions undiagnosed in colleges and competitive exams.
- **Distinct Non-Interchangeable Barriers & Tech Gaps:**
  - *Dyslexia:* Phonological decoding bottleneck makes dense multi-clause text exhausting; TTS (`Immersive Reader`, `Read&Write`) helps decoding but fails on diagrams/math.
  - *Dyscalculia:* Impaired approximate number system / magnitude grounding (Butterworth, 2005); symbolic solvers (`Photomath`) worsen rote symbol-pushing without Concrete-Representational-Abstract (`CRA`) magnitude models (`AL23`).
  - *ADHD & Working-Memory Limits:* Task-initiation paralysis (`CHI EA 2026`, `163`) and loss of intermediate state during multi-step problem solving.

---

### Population D: Learners Facing Regional-Language & EMI Transition Barriers

- **Scale & The "878-Student Paradox":** Per **AISHE 2023–24** (released July 2026, `AL21`), India enrolls **4.50 crore** higher-education students, including **53.4L B.Sc.**, **43.2L B.Tech/B.E.**, **13.9L Polytechnic Diploma** (**67.3% rural institutions!**), and **4.6L Nursing** students. Crucially, AICTE's regional-language B.Tech enrolled **only 878 students nationwide in 2024–25** (`AL21`) because regional-medium Class 12 graduates overwhelmingly enroll in **English-Medium Instruction (EMI)** programs for career mobility — suffering double cognitive load (decoding L2 academic syntax while constructing novel STEM schemas).
- **Why Pure Translation Fails:** `AICTE Anuvadini` (`AL23`) translates books at ~80% raw accuracy into formal/Sanskritized coinages (`धारिता प्रतिघात`) unfamiliar in everyday Hindi/Tamil speech, while stripping the English technical vocabulary students must produce in exams and placements (`179`).

---

### Population E: Learners in Resource-Constrained Environments

- **Scale & Verified Constraints (`ASER 2024`, `AL22`):** Across 6,49,491 surveyed rural children in 605 districts, **89.1%** of 14–16-year-olds have a smartphone at home, **but only 31.4% own a personal phone** (**26.9% of girls vs. 36.2% of boys**!), only **57%** use it for education, and rural connectivity frequently drops to intermittent 2G/3G (`AL22`). Cloud-only streaming AI apps (`Khanmigo`, `Be My AI`, `Gemini Live`) fail under shared-device, low-RAM (2–3 GB), and intermittent-data constraints.

---

### Population F: Compound / Intersectional Barriers (Where Existing Tools Collapse Completely)

The sharpest failure in global assistive tech occurs when **two or more barriers intersect**:
- **Visual Impairment + Indian Language + Low-Cost Shared Android Phone:** Every premier math/STEM accessibility tool (`Texthelp Equatio` £1,000+/yr, `MathCAT` ClearSpeak, `Desmos` English UI, \$3,000 refreshable Nemeth Braille displays) assumes an **English-speaking desktop/iPad user with high-speed Wi-Fi or Braille hardware**. A blind or low-vision student in Uttar Pradesh, Tamil Nadu, Maharashtra, or Karnataka studying in **Hindi, Tamil, Marathi, or Kannada on a ₹7,000 TalkBack Android phone** is hit simultaneously by **unreadable vernacular STEM PDFs (`95.5%` SCERT failure, `AL04`), English-only math screen readers, sighted-biased AI verbosity (`AL09`), and unaffordable hardware**.
- **Dyscalculia/Working-Memory Overload + Regional-Language Word Problems:** Students struggle simultaneously with L2/complex verbal syntax and symbolic number manipulation (`AL18`).

---

## 3. Summary Matrix of Domain Readiness

| Population & Intersection | Problem Severity | Existing Tech Adequacy | Measurable 17-Day PoC Potential | Opportunity Priority |
|---|---|---|---|---|
| **A+D+E: BLV & Print-Disabled Learners in Vernacular Multi-Step STEM & Diagrams** | Critical (Near-total post-Grade 7 STEM exclusion) | Very Low (`TalkBack` 0% on diagrams; `MathCAT` 1-line English only) | **Very High** (`0% -> >85%` task completion + `-65%` auditory load) | **Tier 1 (Highest)** |
| **B+D+E: DHH & Rural Learners on Deictic-Heavy STEM Lecture Videos** | Very High (Split-attention + 400MB video drops) | Low (Bottom captions lose deictic visual targets) | **High** (Storyboard compression + comprehension delta) | **Tier 1 (Runner-Up)** |
| **C+D: Dyscalculia / Working-Memory + Vernacular Word Problems** | High (3%–10% SLD + broad numeracy gap) | Low (Zero dedicated AI dyscalculia tools) | **High** (`SymPy -> CRA` manipulative accuracy) | **Tier 1 (Backup)** |
| **D+E: EMI Polytechnic/Nursing Translanguaging** | High (Millions of students) | Moderate-High (`Gemini`/`ChatGPT` approximate via prompting) | Moderate (Harder to differentiate from AI tutors) | Tier 2 |
