# SVARAGANIT — PHASE FIVE: EXHAUSTIVE COMPETITOR & PRIOR-ART AUDIT

> **Deliverable:** `SVARAGANIT_COMPETITOR_AND_PRIOR_ART_AUDIT.md`  
> **Scope:** Global & Indian Commercial Products, Open-Source AT, Research Prototypes, Manual Workflows, and 8-Level Prior-Art Assessment  
> **Source Ledger:** [SVARAGANIT_SOURCE_REGISTER.csv](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/SVARAGANIT_SOURCE_REGISTER.csv)

---

## 1. Critical Audit Discovery: Prior Art Omitted in `SvaraGanit v3.0`

Our independent prior-art search uncovered **five directly relevant commercial and academic systems** that the original `v3.0` competitor report missed completely:

1. **`MathVoice` (`https://mathvoice.app`, 2026 Commercial SaaS — `SV13`):** Offers browser-based English voice-controlled **surgical AST editing** (`"change the denominator to n"` via `normalize`, `intent`, `mutate` APIs), WCAG 2.2 AA, `aria-live` step announcements, MathML output for `NVDA + MathCAT` / `JAWS`, Free for students, `\$19–\$49/mo` B2B API, plus Word/Docs/Obsidian/VS Code plugins. *Impact on `SvaraGanit`:* **Falsifies any claim that "voice-driven surgical math AST editing for blind students" is unique!**
2. **`Phoenix` (ACM ASSETS 2025 — `SV14`) & `StereoMath` (ACM ASSETS 2024 — `SV15`):** Peer-reviewed prototypes demonstrating LLM context-aware English spoken math editing (`Phoenix`) and spatial-audio stereo/musical equation navigation (`StereoMath`).
3. **`Access8Math v5.0` (May 2026 NVDA Add-on + Web Editor — `SV16`):** Free open-source NVDA add-on (1,150+ downloads on v5.0 alone) providing customizable pause durations between math segments, interactive subtree zoom, LaTeX command menus, and two-way sighted-teacher HTML homework export.
4. **`Vision Empower MathPad` (NIEPVD / Vision Empower / XRCVC — `SV11`):** Physical tactile grid + Nemeth Braille tile prototype created specifically for blind Indian learners to preserve multi-step spatial math work beyond the Taylor Frame.
5. **`codemantra accessibilityInsight` (550 Chennai staff, 300+ clients — `SV30`):** Enterprise IDP/remediation suite (`accessibilityCheck`, `accessibilityFix`, `accessibilityReview`) already automating PDF/UA, Word, and EPUB tagging, MathML conversion, and figure alt-text for higher-ed and publishers. *Impact on `SvaraGanit`:* **Invalidates `v3.0`'s naive plan to sell basic PDF tagging to `Codemantra` or `Straive`!**

---

## 2. Comprehensive Competitor & Alternative Profiles (16 Key Systems + Manual Workarounds)

| System / Workflow | Org & Official Source | Target Users & Pricing | Actual Verified Capabilities | Verified Limitations & User Pain | Overlap w/ `SvaraGanit v4` |
|---|---|---|---|---|---|
| **1. MathVoice** | MathVoice (`mathvoice.app`, `SV13`) | BLV & STEM writers; Free learners, `\$19–\$49/mo` API | Surgical English voice-to-AST mutation of a single LaTeX formula; `aria-live` + MathML; Word/Docs/Overleaf add-ins; client-side Web Speech. | **1. Single-formula syntactic editor only** (no `SymPy` mathematical equivalence, no multi-step derivation ledger, no misconception feedback). **2. English-only** (relies on `MathCAT`). **3. Zero PDF/diagram/table ingestion or offline exam slate.** | **Partial** (Overlaps on voice AST node mutation; zero overlap on symbolic reasoning, Indic math, diagrams, or exam slate) |
| **2. Texthelp Equatio** | Everway / Texthelp (`everway.com`, `SV33`) | K-12/HEd dyslexic & AT users; `~£1,000+/yr` school license | Screenshot math OCR, English speech-to-math dictation, Mathspace digital canvas, Word/G-Suite toolbar. | Sighted-heavy toolbar UX; rigid dictation phrasing (`Phoenix` `SV14`); zero Indian languages; no circuit/geometry diagram topological verification or `SymPy` misconception fading. | **Partial** |
| **3. Access8Math 5.0** | Tseng Woody (`github.com/tsengwoody/Access8Math`, `SV16`) | Desktop `NVDA` blind students & teachers; Free OSS | MathML reading with custom segment pauses, arrow-key subtree zoom, LaTeX command-menu writing, teacher HTML export. | **Windows `NVDA` desktop only** (zero Android `TalkBack` mobile support); requires typing LaTeX/commands; English/Chinese focus; zero GenAI, zero diagram/table compilation, zero `SymPy` checking. | **Partial** (Overlaps on pauses, subtree zoom, & HTML export) |
| **4. MathCAT (`v0.7.5+`)** | DAISY / Neil Soiffer (`daisy.github.io/MathCAT`, `SV12`) | `NVDA`/`JAWS`/AT developers; Free MIT/Apache OSS | `1–4 ms` Rust/Python/WASM MathML-to-ClearSpeak speech (15 languages) + gold-standard Nemeth & UEB Braille. | **Read-only**; excludes 31,000 multi-step/tabular derivations (`ICCHP 2026`); **supports ZERO Indian languages** (no Hindi, Tamil, Marathi, Kannada). *(Used as an upstream Braille library inside `SvaraGanit v4`!)* | **Complementary Library** |
| **5. Benetech Mathshare** | Benetech (`mathshare.benetech.org`, `SV33`) | K-12 students showing math steps; Free OSS | Line-by-line MathLive equation step editor + text justification + teacher share link. | Non-AI static web form; tedious mobile `TalkBack` virtual-keyboard entry; English-only; cannot ingest PDFs/diagrams or check mathematical validity. | **Partial** (Step ledger concept) |
| **6. Phoenix & StereoMath** | ACM ASSETS '25 & '24 (`SV14`, `SV15`) | Research prototypes (FMD & BLV math) | LLM natural English speech-to-equation (`Phoenix`); musical stereo pan/pitch equation editor (`StereoMath`). | Uncommercialized English research prototypes; no `SymPy` step validation, no Indic prosody, no textbook diagram/table grounding. | **Partial (Academic Prior Art)** |
| **7. MAIDR & Desmos Audio Trace** | UIUC (`maidr.ai`) & Desmos (`SV25`) | BLV chart/graph users; Free | Sonification + Braille + text exploration of coded statistical plots (`MAIDR`) and algebraic functions (`Desmos`). | Require **pre-authored plot JSON/SVG or clean $y=f(x)$** — cannot ingest raster NCERT tables, DC circuits, or geometry figures, nor support multi-step derivations. | **Partial** (Audio graph navigation primitives) |
| **8. Vision Empower (`Subodha`, `IRIS`, `MathPad`) & Raised Lines (IIT-D)** | Vision Empower & RLF (`SV11`, `SV26`, `SV31`) | Indian blind-school students; NGO/CSR funded | Regional-language accessible lessons (`Subodha`), tactile+audio hardware (`IRIS`), physical Nemeth grid (`MathPad`), 40,000+ 3D tactile books (`RLF`). | Require pre-remediated content or physical tactile hardware shipping; give mainstream/exam students **no instant digital scratchpad** for tonight's untagged PDF worksheet. | **Complementary Ecosystem Partners** |
| **9. codemantra `accessibilityInsight` & Equidox** | codemantra (`SV30`), Equidox | Publishers & US/EU universities; Enterprise B2B | Automated + human-review PDF/UA, Word, EPUB tagging, MathML OCR, and static figure alt-text. | Produce **static read-only documents** — solve *reading* a textbook page, NOT *solving* a 5-step problem without a scribe; enterprise pricing inaccessible to Indian coaching/schools. | **Low** (Static compliance vs. active learning/exam workspace) |
| **10. Be My AI / Gemini Guided Learning / Khanmigo / Photomath** | Be My Eyes, Google, Khan Academy (`SV19`, `SV22`, `SV33`) | General BLV (`Be My AI`) or sighted students; Free–`\$20/mo` | Camera VLM chat (`Be My AI`); Socratic chat (`Khanmigo`/`Gemini`); OCR full-step solver (`Photomath`). | `<20%` diagram spatial grounding (`SV19`); 150-word serial `TalkBack` overload (`SV22`); leak answers (`SV27`); cloud-only; **banned in Indian exam halls (`SV08`)**. | **Low** (Fails core non-visual authoring & exam constraints) |
| **11. Manual Taylor Frame / Human Scribe** | Status-quo Indian workaround (`SV06`, `SV08`, `SV11`) | Indian BLV students; ₹150–₹500 frame / Candidate-paid scribe | Physical metal-peg arithmetic slate; human reader/writer in exams. | Taylor Frame erases intermediate steps and baffles mainstream teachers (`SV11`); scribes strip autonomy and carry disqualification risks (`268`). | **Direct Status-Quo Target Replaced** |

---

## 3. Workflow-Level Competitive Matrix (`Full` / `Partial` / `None` / `Uncertain`)

| Core End-to-End Capability | **`SvaraGanit v4.0`** | MathVoice (`SV13`) | Access8Math 5.0 (`SV16`) | Texthelp Equatio | MathCAT + NVDA | Benetech Mathshare | codemantra (`SV30`) | Be My AI / Gemini |
|---|---|---|---|---|---|---|---|---|
| **Ingests untagged NCERT/SCERT/Exam PDFs & reconstructs multi-header tables** | **Full** | None | None | Partial (1-box OCR) | None | None | **Full** (Static PDF/UA) | Partial (Unstructured prose) |
| **3-Way Concordance verification (`Prose <-> Pixel CCL/Betti <-> VLM`) + Confidence Tiers** | **Full** | None | None | None | None | None | Partial (Human QA review) | None (`<20%` grounding) |
| **Zero-double-speak `TalkBack` (Android) + `NVDA` (Desktop) native navigation** | **Full** | Partial (Desktop focus) | Partial (Desktop `NVDA` only) | Partial (Desktop Chrome) | **Full** (Desktop `NVDA`/`JAWS`) | Partial | N/A (Static doc) | Partial (Chat stream) |
| **Unambiguous Hindi, Tamil & Indian-English spoken math prosody (`स्वर-पाठ`)** | **Full** | None | None | None | **None** (`0` Indic langs) | None | Uncertain | Partial (Verbose prose) |
| **Symbol-grounded vernacular Voice-to-AST + Echo-Safe 4-Tile Action Bar** | **Full** | Partial (English 1-formula voice) | Partial (LaTeX menu) | Partial (English dictation) | None | Partial (Keyboard only) | None | None |
| **Stateful multi-step derivation ledger w/ `<=16`-syllable AST Step-Diffs** | **Full** | Partial (1-formula `aria-live`) | None | Partial (Visual Mathspace) | None (`ICCHP '26` gap) | Partial (No concise diff) | None | None |
| **Deterministic `SymPy` step-equivalence + Answer-Redacted Misconception Fading** | **Full** | None | None | None | None | None | None | None (Leaks answers) |
| **DEPwD / XRCVC-Compliant Offline Zero-AI Exam Slate Mode** | **Full** | None (Cloud API) | Partial (Local NVDA LaTeX) | None | None (Read-only) | None | None | None (Banned in exams) |
| **Dual Sighted-Teacher Print HTML/PDF + `MathCAT` Nemeth & `NIEPVD` Bharati Braille** | **Full** | Partial (Word/LaTeX) | Partial (HTML + Nemeth) | Partial (Word/Docs) | Partial (1-line Braille) | Partial (Web link) | Partial (Tagged PDF/EPUB) | None |

---

## 4. Can Users Stitch Existing Tools Together? + 8-Level Prior-Art Assessment

- **Can a student or school combine `Codemantra + MathCAT + MathVoice + Gemini` today?**
  - **No:** (1) `MathCAT` and `MathVoice` speak **zero Hindi, Tamil, Marathi, or Kannada** (`SV12`, `SV13`); (2) `MathVoice` mutates LaTeX text tokens (`"change denominator to n"`) without knowing whether Step 2 follows mathematically from Step 1 or from a resistor diagram; (3) stitching 4 desktop cloud tools fails completely on an ₹8,000 Android `TalkBack` smartphone offline and violates Indian exam-hall anti-AI rules (`SV08`).

### Honest 8-Level Novelty & Reproducibility Assessment
1. **Problem Level (*Moderate Novelty — High Neglect*):** Non-visual math authoring is a recognized HCI grand challenge (`SV12`–`SV16`), but its intersection with Indian vernacular curricula and Supreme-Court-mandated scribe-free exams (`SV09`) is acutely underserved.
2. **Target Population (*High Specificity*):** Indian BLV Grade 8–12 & RPwD competitive-exam learners (`Hindi`/`Tamil`/`English`) on `TalkBack` Android + low-cost `NVDA` laptops.
3. **Workflow (*High Novelty*):** Seamless continuity from **Verified Problem/Table/Diagram Exploration $\to$ Guided Vernacular Step Derivation $\to$ Locked Offline Scribe-Free Exam Slate $\to$ Sighted-Teacher Grading Sheet**.
4. **Product Capability (*High Differentiation*):** Bridges *reading* (`MathCAT`), *editing* (`MathVoice`), *diagram topology* (`SINA`/`TADA`), and *pedagogical CAS tutoring* (`MisconceptDialogue`) in one coherent workspace.
5. **Technical Method (*Engineering Innovation, Not Pure Math Invention*):** 3-Way Cross-Modal Concordance (using graph Betti rank $\beta_1$ + prose entailment to eliminate `v3.0`'s false-SAT bug) + Symbol-Constrained Indic AST Intent Parsing + Screen-Reader-Safe Clause Verbalization.
6. **Architecture (*High Practical Defensibility*):** Canonical `SvaraAST` shared across cloud compiler and zero-AI offline client slate.
7. **Data & Feedback (*Defensible Compounding Asset*):** Paired `(Code-Mixed Indic Utterance, Active Symbol Table -> Canonical AST Action)` logs and Indian NCERT/SCERT/IBPS misconception traces do not exist in public Western corpora (`S2L` is English/Russian only, `SV17`).
8. **Incumbent Replication Speed:** `MathVoice` could add `SymPy` step-checking in **2–3 months for English**, and `OpenAI`/`Google` could improve VLM vision over **12–18 months** — **but neither is building offline DEPwD/CBSE-compliant locked exam slates, Bharati+Nemeth Braille dual exports, or Hindi/Tamil `TalkBack`-native spoken-math prosody for Indian test-prep & state curricula.**
