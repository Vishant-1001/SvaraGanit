# SVARAGANIT — PHASE THREE: DOMAIN-WIDE MULTI-DISCIPLINARY RESEARCH

> **Deliverable:** `SVARAGANIT_DOMAIN_RESEARCH.md`  
> **Scope:** Accessible Education · Learning Sciences · Assistive Technology · Multimodal/Neuro-Symbolic AI · Educational Technology  
> **Source Ledger:** [SVARAGANIT_SOURCE_REGISTER.csv](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/SVARAGANIT_SOURCE_REGISTER.csv)

---

## 1. Accessible Education & Standards Reality

### 1.1 Universal Design for Learning (UDL) Applied to Symbolic STEM
Conventional UDL implementations in EdTech stop at **perceptual substitution** (adding TTS or captions to static text). In mathematics and physics, however, notation serves **two distinct cognitive functions**:
1. **Communicative Archive:** Recording a problem or final answer; and
2. **Epistemic External Memory ("Thinking Surface"):** Offloading intermediate expressions onto paper so human working memory only processes one local transformation at a time (`Maffia et al., 2025`, `SV23`).

True UDL in STEM therefore requires **Multiple Means of Action & Expression** — an accessible externalized working-memory medium where non-visual learners inspect sub-structures, execute local algebraic actions, undo mistakes, and export equivalent visual (`KaTeX`/HTML/PDF) and tactile (`Nemeth`/`Bharati Braille`) representations.

### 1.2 Applicable Technical & Regulatory Standards (Without Fake Compliance Claims)
- **W3C WCAG 2.2 Level AA & WAI-ARIA 1.2:** Governs keyboard operability (`2.1.1`), focus order (`2.4.3`), focus appearance (`2.4.11`), target size (`2.5.8`), reflow at 400% zoom (`1.4.10`), and status messages (`4.1.3`). *Engineering implication:* Compliance cannot be claimed by badge; automated `axe-core`/DOM structural audits check ~30%–40% of issues, while manual `TalkBack` (Android Chrome) and `NVDA` (Windows Chrome/Edge) traversal is mandatory (`SV29`).
- **W3C MathML Core / Presentation MathML 3 & 4 (`intent` attribute):** Standard semantic tree for screen readers (`NVDA + MathCAT`, `JAWS`). Crucially, because `MathCAT` currently lacks **all Indian languages** (`SV12`), relying solely on `<math>` leaves Hindi, Tamil, Marathi, and Kannada learners stranded unless paired with localized structural verbalization!
- **Indian Braille Standards (`NIEPVD Jan 4, 2025 Standard Bharati Braille Unicode` + `Braille Mathematical Code for India / Nemeth`, `SV10`):** Literary Hindi/Tamil/Marathi/Kannada prose uses **6-dot Unicode Bharati Braille (`U+2800–U+283F`)**, whereas mathematical expressions use **Nemeth Code** (standardized for India since 1989 and generated accurately from MathML by `MathCAT`, `SV10`, `SV12`).
- **Indian Exam Assistive Technology Rules (`CBSE CwSN Rules` & `XRCVC Annexure V SOP`, `SV08`):** Exam computers must disable spell-check, predictive text, and **AI assistants**, while saving work locally for invigilator print/backup. This domain constraint is fatal to cloud-only AI wrappers and directly shapes `SvaraGanit v4`'s **Dual-Mode (`Practice` vs. `Locked Offline Exam Slate`)** architecture.

---

## 2. Learning Sciences: Mechanisms Demonstrating Measurable Value

| Mechanism | Empirical Basis | Why Conventional AI Tutors Violate It | Concrete Design Rule in `SvaraGanit v4` |
|---|---|---|---|
| **Intrinsic vs. Extraneous Cognitive Load (`Sweller, 1988/1994`, `SV28`) & Phonological Loop (`Baddeley`)** | Auditory speech decays in ~2 seconds (`4±1` chunks). Reading `45–160` syllables of flat math syntax consumes 100% of working memory on *decoding*, leaving zero capacity for *schema construction*. | Chatbots (`Gemini`, `Khanmigo`, `Be My AI`) output multi-sentence paragraphs plus full re-statements of equations on every turn (`SV22`). | **Hard `<=16`-Syllable Step-Diff Budget:** Never re-read unchanged outer sub-trees; announce *only* `(Action Applied) + (Mutated Subtree) + (1-Phrase Context)`. |
| **Non-Visual Algebraic Structure Sense (`Maffia, Manolino & Miragliotta, 2025`, `SV23`)** | Sighted students perceive `2x + 3` inside `(2x+3)^2 - 5(2x+3) + 6 = 0` via Gestalt spatial grouping; blind students develop equivalent structure sense *only* when sub-expressions can be folded into named auditory chunks (`Chunk A`). | `MathCAT` and `TalkBack` traverse raw operator trees node-by-node without persistent user-named or depth-folded **Structure Chunks** across multi-line derivations (`SV12`). | **Depth-Bounded Structure Folding & Aliasing:** Subtrees of depth $\ge 2$ and $\ge 3$ leaves auto-fold into inspectable chunks (`"हर का कोष्ठक / Denominator Group"`) that learners expand/collapse at will. |
| **Worked-Example Effect, Guidance Fading & Expertise Reversal (`Kalyuga, Ayres, Chandler & Sweller, 2003`, `SV28`)** | Novices learn schemas ~2x faster from worked examples than unguided trial-and-error (`d = 0.52`), *but* fixed heavy scaffolding harms advancing learners (*expertise reversal*). | `Photomath` shows 100% worked solutions permanently (zero fading -> illusion of competence); pure Socratic bots withhold worked examples from novices (overload). | **3-Stage Learner-Overrides-Allowed Fading:** `Stage 1 (Audio Worked Example w/ Self-Explanation Prompt)` $\to$ `Stage 2 (Guided Partial Completion)` $\to$ `Stage 3 (Unassisted Solve + Transfer Check)`. |
| **Constructive Error Remediation (`Chi & Wylie ICAP` + `AACL 2026 MisconceptDialogue`, `SV27`)** | Self-correcting a specific misconception yields far deeper retention than hearing the right step, *only* if feedback targets the exact faulty rule without leaking the final answer. | `AACL 2026` (`SV27`) proved unconstrained LLMs fail to condition on misconception labels (42.1% true remediation) and leak answers ~25%–40% of the time. | **Deterministic `SymPy` Buggy-Rule Perturbation Engine + Answer-Redacted Hint Templates/Verbalizer (`0.0%` answer-token leakage enforced programmatically).** |

---

## 3. Assistive Technologies: Real-World Interaction Constraints

1. **Screen-Reader Audio Channel Contention (`SV29`):**
   - Blind smartphone users run `TalkBack` continuously at **1.5x–2.8x speech rate**. Any web app that invokes `window.speechSynthesis.speak()` concurrently creates **unintelligible overlapping voices**, ignores the user's global screen-reader rate/pitch settings, and sends **zero characters to refreshable Braille displays**.
   - *Domain conclusion:* Screen-reader users must receive math chunks and step-diffs via **DOM focus management + throttled `aria-live="polite"` regions** containing unambiguous natural-language math phrasing, reserving `speechSynthesis` strictly for an opt-in `Self-Voicing Mode` used by low-vision or sighted users who do *not* have a screen reader running.
2. **Mobile ARIA Widget Support Reality (`SV29`):**
   - Complex desktop ARIA patterns (`role="treegrid"`, `aria-activedescendant` grids) exhibit severe focus-jumping and silent announcements on Android `TalkBack` + Chrome.
   - *Domain conclusion:* Use **native `<button>` elements with `aria-expanded`, explicit hierarchical position labels (`"Step 2 of 4, Left Side, Numerator: 2x plus 4"`), and roving `tabindex`** — a pattern that works deterministically across `TalkBack`, `NVDA`, `JAWS`, `VoiceOver`, and external Bluetooth keyboards.
3. **Acoustic Echo in Screen-Reader Voice Input:**
   - Activating `getUserMedia` / `SpeechRecognition` immediately on tap captures the tail of `TalkBack`'s `"Double tap to activate"` announcement.
   - *Domain conclusion:* Enforce a **post-focus acoustic settle window + short non-verbal start earcon** before recording, and **always** provide a parallel non-voice **4-Tile Algebraic Action Bar** so microphone failure never blocks problem solving (`SV29`).

---

## 4. AI, Machine Learning & Symbolic Computation: Where GenAI Helps vs. Hurts

| Sub-Problem | Pure Deterministic / Classical Approach | Pure Probabilistic GenAI Approach | Evidence-Backed Hybrid Allocation in `SvaraGanit v4` |
|---|---|---|---|
| **Spoken Vernacular Math $\to$ AST Operation** | Rigid regex/CFG fails on natural phrasing (*"dono taraf char se guna karo"*, *"invert both sides"*). | Direct Speech-to-LaTeX LLM has **39.7% CER** on spoken math sentences (`ICLR 2026 S2L`, `SV17`) due to homophones & unconstrained syntax. | **Phonetic Normalizer + N-Best ASR (`AAAI 2025 MathSpeech`, `SV18`) $\to$ Symbol-Table-Constrained LLM Intent JSON $\to$ Deterministic AST Builder + `<1s` Read-Back Gate.** |
| **STEM Diagram & Table Extraction** | Classical `OpenCV` Hough transforms shatter zigzag circuit symbols and varied fonts (`BiNSGPS` `SV21`). | Raw VLMs (`GPT-4o`, `Gemini`) score **<20% spatial grounding** (`ICLR 2026 Math Blind`, `SV19`). | **3-Way Cross-Modal Concordance (`SINA` DATE '26 `SV20` + `BiNSGPS` EMNLP '26 `SV21`):** `Prose Givens Parser` $\leftrightarrow$ `Component-Masked CCL Wire Betti-Rank / Table Grid` $\leftrightarrow$ `Constrained VLM Graph` + **`Z3`/`SymPy` Domain Solver** + **Explicit Confidence Tiers (`Verified` / `10s Teacher Confirm` / `Abstain`)**. |
| **Mathematical Step Checking & Simplification** | **`SymPy` / Exact Rational Algebra: 100% exact, deterministic, `<15 ms`, ₹0 cost.** | LLMs hallucinate algebra signs and arithmetic. | **100% Deterministic (`SymPy` on server + canonical algebraic evaluator offline). Zero LLM involvement in correctness judging!** |
| **Misconception Explanation & Bilingual Scaffolding** | Rigid error codes feel robotic on multi-clause word problems. | Unconstrained LLM leaks answers (`SV27`). | **Deterministic Buggy-Rule Match $\to$ Answer-Redacted Context $\to$ Constrained Bilingual Hint Verbalizer (with deterministic offline template fallback).** |

---

## 5. Summary of Key Domain Gaps Driving `v4.0`

1. **The "Reading vs. Solving" Gap:** Existing accessible publishing tools (`MathCAT`, `Sugamya Pustakalaya`, `Codemantra`) stop at making static formulas *readable*; existing voice editors (`MathVoice`, `Equatio`) stop at *dictating isolated English LaTeX strings*. Neither provides a **verified multi-step derivation & diagram-reasoning workspace**.
2. **The "Indic Screen-Reader Math" Vacuum:** Zero support for Hindi, Tamil, Marathi, or Kannada in `MathCAT` (`SV12`) leaves Indian screen-reader learners without unambiguous spoken math prosody.
3. **The "Practice vs. Exam Admissibility" Gap:** No existing AI math workspace provides a compliant **Zero-AI Deterministic Offline Exam Slate** matching Indian CBSE / DEPwD / XRCVC exam hall regulations (`SV08`, `SV09`).
