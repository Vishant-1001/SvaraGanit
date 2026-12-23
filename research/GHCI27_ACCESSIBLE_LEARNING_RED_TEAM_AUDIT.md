# GHCI 27 HACKATHON (TRACK 2) — BRUTAL RED-TEAM AUDIT & TWO-ITERATION DESIGN LOG

> **Document ID:** `GHCI27_ACCESSIBLE_LEARNING_RED_TEAM_AUDIT.md`  
> **Cross-References:** [GHCI27_ACCESSIBLE_LEARNING_FINAL_PRODUCT_SPEC.md](GHCI27_ACCESSIBLE_LEARNING_FINAL_PRODUCT_SPEC.md) · [GHCI27_ACCESSIBLE_LEARNING_TECHNICAL_ARCHITECTURE.md](GHCI27_ACCESSIBLE_LEARNING_TECHNICAL_ARCHITECTURE.md) · [GHCI27_ACCESSIBLE_LEARNING_EVALUATION_PLAN.md](GHCI27_ACCESSIBLE_LEARNING_EVALUATION_PLAN.md)

---

## 1. Sceptical Red-Team Charter

After drafting the initial concept (`v1.0`), we attacked `SvaraGanit` relentlessly from the viewpoints of a **sceptical mathematics-education researcher**, **blind screen-reader power user**, **competing founder (`Texthelp`/`Photomath`)**, **VC analyst**, and **brutal GHCI technical judge**. Below we document **two full design-and-red-team iterations** (`v1.0 -> v2.0 -> v3.0`) and preserve every unresolved risk honestly.

---

## 2. Iteration 1: Attacking Initial Design (`v1.0` -> `v2.0`)

*`v1.0` Initial Sketch:* Upload textbook image $\to$ prompt a multimodal VLM (`GPT-4o` / `Gemini`) to describe the diagram and output MathML $\to$ render touchscreen vibrations along diagram pixels $\to$ read equations aloud via standard TTS and provide conversational Socratic math hints.

| ID & Severity | Red-Team Attack | Evidence & Root Cause | Concrete Engineering Fix in `v2.0` | Difficulty & Residual Risk |
|---|---|---|---|---|
| **RT-1.1 (`CRITICAL` — Technical & Educational Hazard)** | *"Your VLM will hallucinate resistor connections and triangle angles >45% of the time, teaching blind children FALSE physics and math with zero way for them to visually spot the lie!"* | `ICLR 2026 Math Blind` (`AL10`) proved `GPT-4o` & `Qwen2.5-VL` score **<20% on fine-grained diagram spatial grounding**; `ACM UIST 2026` (`AL09`) proved blind users cannot visually verify overconfident VLM claims. | **1. Hybrid Set-of-Mark `OpenCV + OCR + VLM` Compiler:** `OpenCV` detects true line segments, circles, and wire junctions first; VLM only binds OCR labels to detected anchors.<br>**2. Deterministic `SymPy`/`Z3` Invariant Gate:** Verifies geometric/circuit laws (`angle sum = 180°`, closed circuit loops).<br>**3. Calibrated Abstention:** Plays warning earcon and refuses to guess if `UNSAT`! | Medium (`3 days`). Residual: Freehand artistic biology sketches lack `Z3` equations (explicitly scoped out of Round 2 MVP). |
| **RT-1.2 (`CRITICAL` — Accessibility Hardware Physics)** | *"Whole-phone vibration on raster pixels doesn't work for dense STEM diagrams!"* | Standard Android phones have a single whole-chassis `ERM`/`LRA` motor (`ChartA11y`, `AL14`); two wires `<5mm` apart merge into indistinguishable buzz. | **Replaced pixel-vibration reliance with Discrete `TADA`-Style `MSEG` Node-Hopping + WebAudio Stereo Pan/Pitch (`AL14`)**: `TalkBack` left/right swipes hop cleanly across verified semantic nodes (`Node A -> Branch R1, R2 -> Node B`), using vibration solely as crisp vertex-arrival ticks! | Low-Medium (`1.5 days`). Completely eliminates spatial blurring on small screens. |
| **RT-1.3 (`CRITICAL` — Cognitive Overload)** | *"Reading full MathML equations aloud on every step overflows serial auditory working memory!"* | `UIST 2026` (`AL09`) and `Maffia et al., 2025` (`AL08`) prove serial audio floods the ~4–7 chunk working-memory limit when 40-word equations repeat every line. | **Algebraic Structure-Sense AST Folding (`AL08`) + Concise Acoustic Step-Diffs (`AL09`) + Dynamic Operator Pause Prosody (`AL13`)**: Collapses deep sub-trees into named chunks and announces *only* the mutated sub-tree ($\Delta \text{AST}$) after each step (`<16` syllables/step). | Medium (`2 days`). Residual: Very wide matrices (>4×4) still require row/col header queries. |
| **RT-1.4 (`HIGH` — Pedagogical Effectiveness)** | *"Raw LLM Socratic prompts leak the final answer ~30% of the time or ignore the student's actual misconception!"* | `AACL 2026 MisconceptDialogue` (`AL17`) proved raw LLMs fail to condition on misconceptions across 5,000+ dialogues without structural constraints. | **Symbolic `SymPy` Buggy-Rule Matcher + Answer-Redacted Verbalizer + Sweller 3-Stage Guidance Fading (`AL16`)**: `SymPy` diagnoses the exact transformation error; the final numeric answer is **stripped from the LLM verbalizer's context**; scaffolding fades automatically from `Worked -> Completion -> Independent` to prevent invisible simplification ceilings! | Medium (`2 days`). Residual: Unusual multi-error compound steps fall back to generic sub-goal hints. |

---

## 3. Iteration 2: Attacking `v2.0` -> Hardened `SvaraGanit v3.0`

*Panel re-attacked `v2.0` on real Indian language speech messiness, rural shared-phone offline reality, mainstream classroom teacher workflow, and hackathon winter-break validation.*

| ID & Severity | Red-Team Attack | Evidence & Root Cause | Concrete Engineering Fix in `v3.0` | Difficulty & Residual Risk |
|---|---|---|---|---|
| **RT-2.1 (`HIGH` — Multilingual Speech Reality)** | *"Indian students don't speak pure textbook Hindi math! They say code-mixed `'do x square minus char barabar zero'` — standard STT will garble it and penalize the student for ASR errors!"* | Code-switched Indian ASR has 30%–50% higher WER (`164`), and `Ohio J. School Math` (`AL11`/`150`) showed blind students are unfairly penalized for notation typos rather than math errors. | **Code-Mixed Phonetic Spoken-Math Parser + `<1s` Read-Back Confirmation Gate**: Grammar-constrained normalizer handles Devanagari, Tamil, and Romanized Hinglish/Tanglish math idioms and asks *"2x² - 4 = 0 — पक्का?"* before `SymPy` evaluates, cleanly separating ASR errors from math misconceptions! | Medium (`1.5 days`). Residual: Heavy ambient classroom noise (>75 dB) requires push-to-talk close-mic or touch action palette. |
| **RT-2.2 (`HIGH` — Rural Resource Constraints)** | *"If every step calls a cloud LLM/Whisper API, your app dies when a rural girl's shared phone loses 4G!"* | `ASER 2024` (`AL22`): Only `26.9%` of rural girls own a phone; frequent 2G/3G drops in rural India. | **Offline-First `.svara` Pack (`<120 KB`) + On-Device `@cortex-js` CAS + Native OS TTS + Shared-Phone Profile Tiles**: Once a chapter pack is opened once (or shared via WhatsApp), diagram exploration, AST folding, local step-equivalence checking, prosodic native TTS, and multi-child profile switching work **100% offline**! | Medium (`2 days`). Open-ended conversational Socratic explanations gracefully fall back to deterministic local rule hints offline. |
| **RT-2.3 (`MEDIUM` — Inclusive Classroom Adoption)** | *"A mainstream math teacher with 45 students cannot grade an audio-only app!"* | `Benetech Mathshare` (`187`) proved inclusive adoption requires dual student-accessible + teacher-visual output. | **1-Tap Dual Export:** Generates a clean **KaTeX Print PDF** (showing every step & timestamped hint count for the sighted teacher) alongside **ASCII-Nemeth `.BRF` & Accessible HTML** for the blind student! | Low (`1 day`). High institutional appeal. |
| **RT-2.4 (`HIGH` — Hackathon Evaluation Integrity)** | *"Dec 17 – Jan 3 overlaps school Christmas break! How will you validate without faking K-12 student numbers?"* | Indian schools close ~Dec 24–Jan 1 during Round 2 (`AL02`). | **Honest Two-Track Validation:** (1) 90-item automated benchmark on real NCERT Hindi, TN SCERT Tamil, & CUET/IBPS PDFs; (2) Counterbalanced crossover pilot with **adult BLV university students & competitive-exam aspirants** (not bound by K-12 holidays!) + separately tagged screen-curtain cohort, with explicit evidence-tier labels (`EVALUATION_PLAN.md`). | Low (`0` code cost; high scientific integrity). |

---

## 4. Unresolved Risks & Ethical Safeguards Register

1. **Scope Limit on Arbitrary Visual Art & 3D Diagrams:** `SvaraGanit`'s `OpenCV + SymPy/Z3` verifier guarantees high topological precision on **structured 2D STEM diagrams** (Euclidean geometry, DC resistor circuits, ray optics, coordinate/bar/line graphs, and tables). Unstructured shaded biological illustrations (e.g., mitochondria electron micrographs) cannot be formally verified by `Z3` and trigger honest `Unverified Descriptive Mode` disclaimers.
2. **Anti-Ceiling & Non-Diagnostic Guarantees (Phase 12):**
   - `SvaraGanit` **never** diagnoses dyslexia, dyscalculia, visual acuity, or cognitive conditions (`Rule #17`), stores zero clinical tags, and **never locks a student into simplified content** — learners can switch to `Stage 3: Independent Exam Mode` or `Full Symbol Detail` on any problem at any moment.
3. **Institutional Sales-Cycle Realism:** Direct state-government SCERT procurement takes 12–18 months; therefore, our commercial survival relies on **private STEM publishing prepress agencies (EAA / ADA Title II compliance)** and **private Indian test-prep platforms**, treating government adoption strictly as long-term upside.
