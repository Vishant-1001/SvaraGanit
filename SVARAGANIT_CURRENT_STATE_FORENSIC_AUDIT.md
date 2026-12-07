# SVARAGANIT — PHASE ONE: CURRENT STATE & WORKSPACE FORENSIC AUDIT

> **Deliverable:** `SVARAGANIT_CURRENT_STATE_FORENSIC_AUDIT.md`  
> **Audit Timestamp:** December 3, 2026  
> **Inspected Workspace:** [`C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning`](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning) (plus cross-check of [`ghci27-hackathon-blueprint`](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-hackathon-blueprint))  
> **Primary Baseline Spec Audited:** [GHCI27_ACCESSIBLE_LEARNING_FINAL_PRODUCT_SPEC.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_FINAL_PRODUCT_SPEC.md) (`v3.0`)

---

## 1. Executive Reality Check: What Actually Exists Today?

An unsparing filesystem and content inspection of `C:\Users\hehe\.gemini\antigravity\scratch\ghci27-accessible-learning` establishes the following ground truth:

- **Documentation Artifacts Present:** **16 files** (`14` Markdown specifications/reports + `2` CSV ledgers, totaling **167,443 bytes**).
- **Application Source Code Present:** **0 files (`0` lines of Python, TypeScript, JavaScript, Rust, HTML, or CSS).**
- **Executable Tests Present:** **0 files (`0` unit, integration, symbolic, or accessibility tests executed prior to this audit).**
- **Curated Datasets / `.svara` Sample Bundles Present:** **0 files** (`SvaraBench-NCERT-SCERT-v1` is proposed in [GHCI27_ACCESSIBLE_LEARNING_EVALUATION_PLAN.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_EVALUATION_PLAN.md), not yet downloaded or annotated on disk).
- **Configuration / Deployment Manifests Present:** **0 files** (`package.json`, `pyproject.toml`, `Dockerfile`, `docker-compose.yml` do not exist).

> **Forensic Verdict on Baseline State:** Prior to Phase 14 of this investigation, **`SvaraGanit v3.0` was 100% paper architecture ("slideware/specware")**. Every single workflow, latency figure (`18 ms`, `620 ms`), bundle size (`<2 MB` PWA, `<120 KB` `.svara`), and accuracy metric (`>86%` Diagram F1, `>=90%` spoken-math accuracy) in `v3.0` was an **unimplemented engineering target or back-of-the-envelope estimate**, not a measured software artifact.

---

## 2. Complete Workspace File Inventory

All 16 original `v3.0` files have been preserved untouched for full audit traceability:

| File | Size (Bytes) | Actual Content Status | Forensic Assessment |
|---|---:|---|---|
| [GHCI27_ACCESSIBLE_LEARNING_FINAL_PRODUCT_SPEC.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_FINAL_PRODUCT_SPEC.md) | 18,308 | `v3.0` Product Spec | Articulate problem framing, **but** overpromises 5 STEM diagram/math domains + 5 languages simultaneously and relies on a flawed `Z3` verification assumption. |
| [GHCI27_ACCESSIBLE_LEARNING_TECHNICAL_ARCHITECTURE.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_TECHNICAL_ARCHITECTURE.md) | 11,339 | `v3.0` System Design | Contains **three severe hidden technical flaws**: (1) `window.speechSynthesis` + `TalkBack` double-speaking conflict; (2) mobile `ARIA TreeGrid` fragility; (3) DIY 1-day Nemeth `.BRF` serializer. |
| [GHCI27_ACCESSIBLE_LEARNING_COMPETITOR_INTELLIGENCE.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_COMPETITOR_INTELLIGENCE.md) | 12,450 | 24-Competitor Review | Missed **four directly overlapping systems**: **`MathVoice` (`mathvoice.app`)**, **`Phoenix` (ASSETS '25)**, **`StereoMath` (ASSETS '24)**, **`Access8Math 5.0`**, and **`Vision Empower MathPad`**. |
| [GHCI27_ACCESSIBLE_LEARNING_BUSINESS_MODEL.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_BUSINESS_MODEL.md) | 8,064 | B2B SaaS Model | Misidentified `Codemantra`/`Straive` as lacking AI PDF remediation (`Codemantra` already sells `accessibilityInsight` to 300+ clients!) and missed India's 2025–2026 Supreme Court screen-reader exam mandates. |
| [GHCI27_ACCESSIBLE_LEARNING_RESEARCH_PAPER_SYNTHESIS.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_RESEARCH_PAPER_SYNTHESIS.md) | 11,901 | 9-Paper Synthesis | Strong HCI/learning citations, **but** missed `S2L` (ICLR '26: 39.7% spoken-math CER), `MathSpeech` (AAAI '25), `SINA` (DATE '26 circuit netlists), and `BiNSGPS` (EMNLP '26). |
| [GHCI27_ACCESSIBLE_LEARNING_EVALUATION_PLAN.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_EVALUATION_PLAN.md) | 8,280 | Validation Design | Good separation of accessibility vs. transfer; needs false-acceptance (`Z3` false-SAT) and exam-mode compliance metrics. |
| [GHCI27_ACCESSIBLE_LEARNING_RED_TEAM_AUDIT.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_RED_TEAM_AUDIT.md) | 9,210 | `v1->v3` Red-Team | Caught surface VLM & vibration bugs, **but failed to catch** `Z3` semantic swap blindness, `TalkBack` double-speaking, `MathVoice` prior art, and exam-hall AI bans (`SV08`). |
| Remaining 9 Research/Selection Files (`DOMAIN`, `SCIENCE`, `WHITESPACE`, `SCORECARD`, `FINAL_SELECTION`, `NOVELTY`, `MVP_ROADMAP`, `MASTER_REPORT`, `SOURCE_REGISTER`) | 87,891 | Supporting Track 2 Docs | Useful domain context; superseded as primary product definition by the `SVARAGANIT_*_V4` suite. |

---

## 3. Granular Capability & Implementation Status Matrix (`v3.0` Audit)

Every capability claimed in `GHCI27_ACCESSIBLE_LEARNING_FINAL_PRODUCT_SPEC.md` is classified strictly under the 6-tier forensic taxonomy (*1. Conceptually proposed · 2. Designed but unimplemented · 3. Partially implemented · 4. Functioning & tested · 5. Independently validated · 6. Unverified claim*):

| ID | Proposed `v3.0` Capability | Intended User | Problem Addressed | Pre-Audit Status | Technical Dependencies | Research Basis | Existing Alternatives | Evidence of Effectiveness | Impl. Complexity | Maint. Cost | Strategic Verdict for `v4.0` |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **C1** | PDF Watermark Strip & Multi-Header Table Reconstructor | BLV Student / Teacher | 63.6% NCERT & 95.5% SCERT PDFs break reading order (`SV04`). | **2. Designed, Unimplemented** (+ **6. Unverified** `<120 KB` size) | `PyMuPDF`/`Docling`, JSON Table Schema | Strong (`SV04`, `SV15`) | `Codemantra`, `Equidox` (static PDFs) | High for structured DI tables | Medium | Low | **RETAIN & IMPLEMENT CORE** |
| **C2** | `OpenCV Hough` + `Set-of-Mark VLM` + `Z3` Diagram Compiler (Geometry, Circuits, Ray Optics, Charts) | BLV Student | Raw VLMs score `<20%` spatial grounding (`SV19`). | **1. Conceptually Proposed** + **6. Flawed Claim** (`Z3` 2-terminal check misses series/parallel swaps!) | `OpenCV`, `PaddleOCR`, `Gemini 2.5 Flash`, `Z3` | Partial — `Hough` & one-way `Z3` contradicted by `SINA` (`SV20`) & `BiNSGPS` (`SV21`) | `IRIS` tactile hardware (`SV26`), `MAIDR` (pre-coded charts) | Unproven on ray optics; strong *only* with 3-way concordance | **Very High** (if 4 domains) | High | **RE-ENGINEER (`3-Way Concordance + Betti Invariant`); CUT Ray Optics from MVP** |
| **C3** | `ARIA TreeGrid` + `WebAudio` Stereo Pan/Pitch Explorer | BLV Student | Linear reading loses 2D graph/equation hierarchy. | **2. Designed, Unimplemented** | Browser ARIA, `WebAudio API` | `TADA`/`MAIDR` (`SV25`), `StereoMath` (`SV15`) | `MAIDR`, `Desmos`, `StereoMath` | Proven for discrete nodes; **broken** if `role="treegrid"` used on mobile `TalkBack` (`SV29`) | Medium | Low | **RE-ENGINEER (Replace `TreeGrid` with Roving-Focus Disclosure List + Optional Earcons)** |
| **C4** | Structure-Sense AST Folding & Concise Step-Diffs (`<=16` syllables) | BLV / Working-Memory-Limited Learner | 42–160 syllable equations overflow phonological loop (`SV22`, `SV23`). | **2. Designed, Unimplemented** | Math AST (`SymPy` / MathJSON), LCA Tree-Diff | Strong (`Maffia 2025` `SV23`; `UIST 2026` `SV22`) | `MathCAT` (1-line only, no step-diff), `Access8Math` (zoom only) | High theoretical & HCI support | Medium | Low | **RETAIN AS CORE INNOVATION & IMPLEMENT/TEST** |
| **C5** | Dynamic Pause Sequencer via `window.speechSynthesis` | BLV Student | Flat TTS causes `(a+b)/c` bracket ambiguity (`SV24`). | **2. Designed, Unimplemented** (**CRITICAL BUG** with `TalkBack`!) | `Web Speech API` | `ACM 2023` (`SV24`) | `MathCAT`, `Access8Math` (desktop English/Chinese) | **Conflicts with `TalkBack`/`NVDA` (`double-speaking`, `SV29`)!** | Medium | Medium | **REDESIGN (Punctuation/Clause Indic Verbalizer for Screen Readers; `speechSynthesis` ONLY when SR is OFF)** |
| **C6** | Free-Form Vernacular Voice-to-AST Scratchpad (5 Languages) | BLV / Dysgraphic Student | Cannot write multi-step derivations without human scribe (`SV06`, `SV07`). | **1. Conceptually Proposed** + **6. Overoptimistic `>=90%` claim** | `Whisper`/`Sarvam` STT, LLM JSON parser | `S2L` (`SV17`: 39.7% CER!) shows free-form speech-to-LaTeX is error-prone | `MathVoice` (`SV13`, English 1-line edit), `Equatio`, `Phoenix` (`SV14`) | Requires symbol-table grammar + N-best ASR + touch fallback | High | Medium | **RE-ENGINEER (`Symbol-Grounded Action Grammar` + `Echo-Safe Mic` + `Non-Voice Action Bar`; Focus 3 Languages in MVP)** |
| **C7** | `SymPy` Buggy-Rule Classifier & Answer-Blind Guidance Fading | Learner | Raw LLMs leak answers & ignore misconceptions (`SV27`). | **2. Designed, Unimplemented** | `SymPy`, Buggy-Rule Engine, Redacted LLM | Strong (`MisconceptDialogue` `SV27`, `Sweller` `SV28`) | `Khanmigo` (unverified chat), `Photomath` (leaks full steps) | High when paired with unassisted transfer checks | Medium | Low | **RETAIN & IMPLEMENT DETERMINISTIC KERNEL** |
| **C8** | Offline `.svara` Packs + `@cortex-js` Local CAS | Rural / Exam Learner | Intermittent data (`SV32`) + **Exam Hall AI Ban (`SV08`)**! | **2. Designed, Unimplemented** | `IndexedDB`, Service Worker, JS CAS | `ASER 2024` (`SV32`), `XRCVC SOP` (`SV08`) | `MathCAT` (offline read-only) | Essential — and unlocks **Certified Scribe-Free Exam Mode**! | Medium | Low | **ELEVATE TO DUAL-MODE (`Guided Practice` vs. `Locked Offline Exam Slate`)** |
| **C9** | Sighted-Teacher KaTeX PDF + DIY 1-Day ASCII-Nemeth `.BRF` Serializer | Mainstream Teacher & Braille Reader | Sighted teachers cannot read Braille (`SV11`); Braille users need `.BRF`. | **1. Conceptually Proposed** (**Flawed DIY `.BRF` plan**) | `KaTeX`/HTML print, `MathCAT` + `Bharati Braille` | `MathCAT` (`SV12`), `NIEPVD 2025` (`SV10`) | `Mathshare` (web link), `Access8Math` (HTML), `BrailleBlaster` | DIY Nemeth in 1 day is guaranteed to fail context rules! | Low (if using `MathCAT`) | Low | **FIX (Use `MathCAT` for Nemeth/UEB + `NIEPVD 2025` Unicode Bharati Braille + Print HTML/PDF)** |

---

## 4. End-to-End Architecture & Data-Flow Compatibility Audit

Tracing data flow across `v3.0`'s [GHCI27_ACCESSIBLE_LEARNING_TECHNICAL_ARCHITECTURE.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_TECHNICAL_ARCHITECTURE.md) exposed **four structural incompatibilities**:

1. **Server `SymPy` AST $\neq$ Client `@cortex-js` MathJSON AST:** `v3.0` assumed seamless round-tripping between Python `SymPy` `srepr` trees on the server and `@cortex-js` `MathJSON` on the client without defining a canonical intermediate AST schema. Without a shared canonical JSON AST (`SvaraAST`), node IDs and `ChunkAlias` pointers break across online/offline transitions.
2. **Screen-Reader Accessibility Tree Bypass:** Routing math speech directly to `window.speechSynthesis` bypasses the browser Accessibility Tree (`AXTree`), breaking both `TalkBack` gesture navigation and Bluetooth refreshable Braille displays (`SV29`).
3. **False-Positive `Z3` Verification Certificate:** Because `v3.0`'s `Gate` module only checked single-modality graph well-formedness (`degree >= 2`, `R > 0`, `sum(angles) == 180`), any topological hallucination by `Gemini 2.5 Flash` that happened to form a valid closed graph received a cryptographic-sounding `"VERIFIED"` status.
4. **Missing Exam-Integrity Boundary:** `v3.0` mixed AI step parsing, `SymPy` simplification, and Socratic hinting in the same workspace without a hard deterministic boundary — rendering the tool inadmissible under CBSE and XRCVC Annexure V assistive-technology examination rules (`SV08`).

Each of these findings is carried forward into our independent research (`Phases 2–5`), brutal multi-persona audit (`Phase 7`), first-principles `v4.0` redesign (`Phases 8–9`), and actual tested reference engine implementation (`Phase 14`).
