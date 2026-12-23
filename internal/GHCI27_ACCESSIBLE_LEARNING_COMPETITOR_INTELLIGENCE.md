# GHCI 27 Hackathon (Track 2) — Exhaustive Competitor & Product Intelligence

> **Document ID:** `GHCI27_ACCESSIBLE_LEARNING_COMPETITOR_INTELLIGENCE.md`  
> **Cross-References:** [GHCI27_ACCESSIBLE_LEARNING_SOURCE_REGISTER.csv](../research/GHCI27_ACCESSIBLE_LEARNING_SOURCE_REGISTER.csv) · [GHCI27_ACCESSIBLE_LEARNING_NOVELTY_AUDIT.md](GHCI27_ACCESSIBLE_LEARNING_NOVELTY_AUDIT.md) · [GHCI27_ACCESSIBLE_LEARNING_FINAL_PRODUCT_SPEC.md](../research/GHCI27_ACCESSIBLE_LEARNING_FINAL_PRODUCT_SPEC.md)

---

## 1. Global & Indian Competitive Ecosystem Map

We audited **24 products across all 5 categories mandated in Phase 5** (AI Tutors, Assistive Tech, Document/Math/Diagram Accessibility, Multilingual Indian EdTech, and Adaptive/SLD Systems) using current late-2026 documentation and pricing (`AL11`, `AL14`, `AL23`).

### Category-by-Category Deep Audit

#### A. AI Tutors & Personalised Learning Platforms
1. **Khanmigo (`khanacademy.org`)** (`AL23`): Socratic AI tutor ($4/mo or $44/yr for learners; free for teachers). **Strengths:** Hint-first pedagogy, curriculum alignment. **Verified Limitations:** Cloud-only (zero offline), English/Spanish-dominant (no Hindi/Tamil spoken-math AST authoring), occasional arithmetic errors (`AL23`), and not an eyes-free `TalkBack` multi-step algebra/diagram scratchpad.
2. **Google Gemini Guided Learning & Gemini Notebook (formerly NotebookLM)** (`AL23`): Free / $4.99–$19.99/mo (`Flash-Lite` on free tier since Oct 2026). **Strengths:** Guided probing questions, Classroom integration, grounded audio overviews/quizzes. **Verified Limitations:** Subject to `Math Blind` (<20% fine-grained diagram spatial grounding, `AL10`) and `Sighted-Default Bias` (`AL09`); cannot act as a deterministic `SymPy`-step-diffed screen-reader algebra editor. *(Note: `Socratic by Google` was retired and redirects to Google Lens homework, `AL23`.)*
3. **Photomath (Google) & Wolfram Alpha** (`AL23`): Free basic / $9.99/mo Plus. **Strengths:** Exact OCR-to-CAS symbolic steps. **Verified Limitations:** **Shows full solutions immediately** (violating constructive learning/worked-example fading, `AL16`), visual-first UI, weak on regional Indian word problems and physics/ray/circuit topology exploration.
4. **Duolingo Max ($6.99–$12.99/mo) & Quizlet AI ($2.99–$7.99/mo)** (`AL23`): Language roleplay and flashcard memorization; zero non-visual STEM derivation or diagram topology functionality.

#### B. Assistive & Screen-Reader Technologies
5. **Be My Eyes (`Be My AI`) · Microsoft Seeing AI · Envision AI** (`AL09`, `AL15`, `91`): Free mobile visual-assistance apps. **Strengths:** Excellent everyday scene/label description. **Verified Limitations:** Request-response prose monologues flood serial auditory working memory (`UIST 2026`, `AL09`), hallucinate >50% of geometric/circuit primitives (`ICLR 2026`, `AL10`), require live internet, and provide zero step-by-step math authoring.
6. **Android TalkBack & Apple VoiceOver**: Native OS screen readers (free). **Strengths:** Universal OS navigation, offline TTS. **Verified Limitations:** Announce `"Unlabeled Graphic"` on raster STEM diagrams and read raw PDF equations/tables out of structural order (`AL04`).
7. **Microsoft Immersive Reader · Texthelp Read&Write (from £1,000/yr institutional) · Speechify · NaturalReader** (`AL23`): **Strengths:** Syllable splitting, line focus, dyslexia-friendly TTS. **Verified Limitations:** Built for **1D prose literacy**, not 2D algebraic manipulation or physics/geometry diagram topology.

#### C. Mathematical, Diagram & Document Accessibility Tools (Closest Adjacent Prior Art)
8. **Texthelp Equatio (`everway.com` / `texthelp.com`)** (`AL23`): Institutional subscription (bundled/tiered around £1,000+/yr school-wide; desktop/Chrome focus). **Strengths:** English speech-to-math dictation, screenshot math reader, Mathspace. **Verified Limitations:** Desktop/Chrome-heavy, no Hindi/Tamil/Marathi/Kannada code-mixed spoken-math compiler, no raster circuit/optics/geometry topological verifier, no `UIST 2026`-style concise step-diff working-memory compression, and no `SymPy`-driven faded misconception diagnosis.
9. **Benetech Mathshare (`mathshare.benetech.org`)** (`187`): Free open-source web app (launched 2018). **Strengths:** Lets students record line-by-line algebra steps and type reasons for sighted teachers. **Verified Limitations:** **Zero GenAI**, manual MathLive keyboard entry, no voice-to-AST transformation in Indian languages, no diagram/PDF ingestion, and no automated misconception checking (`187`).
10. **MathCAT (`daisy.github.io/MathCAT`)** (`AL11`): Open-source Rust library for `NVDA`. **Strengths:** 1–4ms MathML-to-ClearSpeak & Nemeth/UEB Braille. **Verified Limitations:** **Read-only**, desktop `NVDA`-centric, English-centric rules, and **explicitly excludes multi-step tabular derivations** (`ICCHP 2026`, `AL11`).
11. **Desmos Accessible Graphing Calculator & MAIDR (`maidr.ai`, UIUC)** (`AL14`, `75`): Free / MIT OSS. **Strengths:** Best-in-class function Audio Trace (`Desmos`) and statistical chart Braille+Text+Sonification (`MAIDR`). **Verified Limitations:** Require **clean algebraic formulas or structured chart JSON/SVG** — neither can ingest a raster NCERT PDF/photo of a **Wheatstone bridge, concave mirror ray diagram, or Euclidean geometry proof**, nor act as a multi-step equation derivation scratchpad.
12. **Vision Empower (`Subodha` + `IRIS`) & Raised Lines Foundation (IIT Delhi)** (`AL07`, `48`): **Strengths:** Deeply co-designed with blind Indian students in regional languages. **Verified Limitations:** Require pre-authored human remediation or physical embossed tactile sheets + custom `IRIS` hardware (`AL07`), leaving mainstream students helpless when handed a new worksheet or competitive exam PDF tonight.

#### D. Multilingual Indian EdTech & Adaptive Systems
13. **AICTE Anuvadini (`anuvadini.aicte-india.org`)** (`48`, `AL21`): Free 22-language document/video translator (~80% raw accuracy before human review, `146`). **Verified Limitations:** Literal prose translation into formal coinages; zero non-visual diagram graph compilation or active math scratchpad.
14. **PhysicsWallah (`Alakh AI`) · Doubtnut · iPrep · Microsoft Shiksha Copilot** (`76`, `149`): Strong affordable vernacular video/chat prep (`PW` ₹4,200/yr) and teacher lesson planning (`Shiksha Copilot`, 30k teachers). **Verified Limitations:** Sighted-default UIs (`PW`/`Doubtnut` rely heavily on visual whiteboard videos and handwritten image solutions completely inaccessible to `TalkBack`).

---

## 2. Mandatory 12-Dimension Feature & Workflow Overlap Matrix (`SvaraGanit` vs. Closest Competitors)

Legend: **Full** = Verified equivalent capability · **Partial** = Limited/adjacent capability · **None** = No verified capability · **Uncertain** = Undocumented

| Dimension | `SvaraGanit` (Proposed) | Texthelp Equatio | Benetech Mathshare | MathCAT + NVDA | MAIDR / Desmos | Be My AI / Gemini | AICTE Anuvadini |
|---|---|---|---|---|---|---|---|
| **1. Target Population** | BLV & print-disabled STEM learners (India vernacular + global) | K-12/Higher-Ed general & dyslexic/AT students (US/UK) | K-12 students showing math work (English) | Desktop blind `NVDA` / Braille readers | BLV chart/function explorers | General BLV daily visual QA | Sighted vernacular Indian students |
| **2. Core Problem Solved** | Independent vernacular diagram comprehension + multi-step STEM authoring without scribes | Digital math typing, screenshot OCR & dictation | Manual step-by-step equation logging | Single-line MathML speech & Nemeth Braille | Statistical plot & function sonification | Ad-hoc camera scene & page description | Bulk textbook literal translation |
| **3. Input Formats** | Raster STEM PDFs, smartphone photos, LaTeX/MathML, & vernacular voice | Screenshots, typed/dictated English math | Manually typed problems / LMS links | Pre-authored MathML only | Coded JSON/SVG plots or typed $f(x)$ | Camera photos & PDFs | PDF, DOCX, video |
| **4. Core Workflow** | Scan/Import $\to$ Explore Verified Graph/AST $\to$ Speak Vernacular Step $\to$ `SymPy` Check & Diff $\to$ Export PDF/.BRF | Screenshot $\to$ Read aloud $\to$ Edit in toolbar $\to$ Insert in Word | Read prompt $\to$ Type each line manually $\to$ Share URL | Focus MathML $\to$ Arrow-key 1-line tree read | Load chart $\to$ Keyboard/touch audio trace | Snap photo $\to$ Listen to long prose chat | Upload PDF $\to$ Download translated PDF |
| **5. Accessibility Mechanisms** | Structure-sense AST folding, Concise Step-Diffs, Dynamic Prosody, Node-Hop + Stereo Audio, TalkBack/NVDA, `.BRF` | TTS math reading, prediction, screen-reader toolbar | Navigable MathLive steps + text reason box | ClearSpeak + Nemeth/UEB 1-line Braille | Audio Trace pitch/pan + 1D Braille (`MAIDR`) | Screen-reader chat prose | Standard TTS audio |
| **6. AI Capabilities** | Hybrid `OpenCV+VLM+SymPy/Z3` diagram compiler + Vernacular Voice-to-AST LLM + Answer-Blind Diagnostic Verbalizer | Math OCR & speech-to-math prediction | **None** (Non-AI) | **None** (Rule-based Rust) | Optional LLM plot text summary (`MAIDR`) | End-to-end VLM prose generation | Neural Machine Translation + TTS |
| **7. Adaptation Mechanisms** | Sweller 3-stage Guidance Fading + user-controlled chunk depth, prosody pause, & bilingual term toggle | Static toolbar settings | Manual teacher problem templates | Verbosity preference rules (`ClearSpeak`) | Playback speed & tone settings | Ad-hoc user prompting | Static target language choice |
| **8. Learning Assessment** | Deterministic `SymPy` step-equivalence + buggy-rule misconception taxonomy + unassisted transfer check | Manual teacher grading in Mathspace | Manual teacher review | **None** | **None** | Unverified chat quizzes (answers leaked) | **None** |
| **9. Indian Language Support** | **Full** (Hindi, Tamil, Marathi, Kannada + code-mixed spoken math & bilingual STEM terms) | **None** for Indic spoken-math dictation | **None** (English UI) | **None** for Indic math speech rules | **None** (English descriptions) | **Partial** (Prose chat in Hindi/Tamil; uncalibrated math) | **Full** (22 languages, prose only) |
| **10. Offline Capabilities** | **Hybrid Offline PWA**: `<120 KB` `.svara` chapter packs + local AST/CAS step-diffs + native Android TTS work 100% offline | **None / Partial** (Cloud license & speech) | **None** (Web-only) | **Full** (Desktop local library, no authoring) | **Partial** (Local JS rendering once coded) | **None** (100% Cloud API) | **None** (Cloud portal) |
| **11. Technical Architecture** | Neuro-symbolic `MSEG` graph (`CV+VLM+SymPy/Z3`) + Offline-first TalkBack PWA | Proprietary desktop/Chrome extension | React + MathLive static web app | Rust MathML rule engine | TypeScript SVG/Canvas sonification | Cloud VLM wrapper | Cloud NMT pipeline |
| **12. Output & User Outcomes** | Scribe-free STEM mastery + Dual Sighted-Teacher LaTeX PDF & Student `.BRF`/HTML | Word/Google Doc equation insertion | Web link of typed steps | Ephemeral audio / 1-line Braille | Ephemeral chart exploration | Ephemeral chat answer | Translated static PDF |

---

## 3. Reproducibility & Moat Assessment: Could an Incumbent Copy `SvaraGanit` in a Routine Update?

- **Could `ChatGPT` / `Gemini` / `Be My AI` copy this via a prompt update?** **No.** Foundation VLMs are autoregressive token predictors: without deterministic `OpenCV` primitive anchors + `SymPy`/`Z3` geometric/Kirchhoff constraint solving, they fail `<20%` spatial grounding (`AL10`); without a persistent stateful `MSEG` AST and client-side `SymPy` diff engine, they cannot maintain non-visual cursor focus, dynamic prosodic pauses, or offline `TalkBack` swipe manipulation.
- **Could `Texthelp Equatio` or `Photomath` add this easily?** `Photomath` is architecturally an answer-display app for sighted students (`$9.99/mo`), opposite to non-visual constructive authoring. `Equatio` is built for Western G-Suite/Word desktop typing; adding **Indic code-mixed spoken-math-to-AST compilation + raster physics/geometry `Z3` diagram compilation + low-RAM Android `TalkBack` offline `.svara` packs** requires re-architecting their core stack and speech-math grammars from scratch.
