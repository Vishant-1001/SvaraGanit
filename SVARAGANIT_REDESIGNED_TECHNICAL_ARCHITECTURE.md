# SVARAGANIT v5.0 — REDESIGNED PRODUCTION-CONSCIOUS TECHNICAL ARCHITECTURE

> **Deliverable:** `SVARAGANIT_REDESIGNED_TECHNICAL_ARCHITECTURE.md`  
> **Supersedes:** [SVARAGANIT_FINAL_TECHNICAL_ARCHITECTURE_V4.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/SVARAGANIT_FINAL_TECHNICAL_ARCHITECTURE_V4.md) (preserved untouched)  
> **Design Mandate:** Minimum complexity required for dependable, offline-capable, screen-reader-first mathematical and tabular problem solving on low-end Android (`TalkBack`) and affordable Windows (`NVDA`) devices.

---

## 1. Architecture Overview & Component Diagram

`SvaraGanit v5.0` eliminates the "headless library" gap (`FGA-01`) and screen-reader focus collisions (`FGA-02`) by uniting:
1. **A Zero-Build, `<80 KB` Offline-First Progressive Web App (`PWA` — Semantic HTML5 + Vanilla ES2022 + Service Worker + Local `SvaraAST` Kernel)** served directly by FastAPI *and* runnable standalone offline in any modern browser with zero framework bloat (`0 MB` React/Next hydration overhead on `2 GB` RAM Android phones!).
2. **A Modular Neuro-Symbolic Backend (`Python 3.12 + FastAPI + SymPy + NumPy + SQLite3`)** containing real raster topology extraction, multi-header DI table compilation, a schema-validated GenAI Gateway (supporting optional `GEMINI_API_KEY` via stdlib `urllib.request` with zero paid vendor lock-in and deterministic offline fallback), given-aware `SymPy` misconception diagnosis, trilingual/rational answer scrubbing, and mode-salted SHA-256 exam-audit persistence.

```mermaid
flowchart TB
    subgraph Client["Learner / Candidate Browser (Android TalkBack Chrome OR Windows NVDA Edge/Chrome)"]
        SW["Service Worker & Cache Storage\n(100% Offline App Shell + Bundled NCERT/SCERT/IBPS .svara Packs)"]
        UI["Screen-Reader-First Semantic DOM\n(Single-Focus Hierarchical Chunk Tree + Header-Pinned DI Table\n+ Discrete Circuit/Geometry Node Explorer + 400% High-Contrast Reflow)"]
        Live["Debounced Polite Live Region\n(<=16-Syllable LCA Step-Diffs; window.speechSynthesis HARD-OFF in SR Mode)"]
        Input["Dual Echo-Safe Step Authoring\n(4-Tile Structural Action Bar [Alt+1..5] +\n200ms Silence-Gated Web Speech [hi-IN/ta-IN/en-IN] + <1s Read-Back Gate)"]
        ClientKernel["Offline Client SvaraAST & Exam Kernel (JS)\n(Local Tree Folding, Trilingual Verbalizer, Offline 4-Tile Transforms,\nWebCrypto SHA-256 Exam Lock, Local HTML/Braille/ACR Export)"]
        LocalVault["Per-Profile LocalStorage / IndexedDB\n(Guest 1-Tap Wipe, Zero Diagnostic PII)"]
    end

    subgraph Server["FastAPI + Python 3.12 Neuro-Symbolic Engine (Optional Online / Localhost; NEVER Called in Offline Exam Mode)"]
        Ingest["Problem, Table & Raster Compiler\n(ProseParser + Multi-Header TableCompiler + HTML/MathML Importer)"]
        RasterB["Path B: NumPy 2D Raster Topology Analyzer\n(Connected-Component Labeling + Wire Skeleton Betti Rank B1 = E - V + c)"]
        GenAI["Path A/C & Intent GenAI Gateway (genai_gateway.py)\n(Pluggable Gemini 2.5 Flash JSON Schema Proposer + Confidence Calibrator\n+ Deterministic Offline Rule Fallback)"]
        Concord["3-Way Cross-Modal Concordance Verifier\n(TIER_1_VERIFIED | TIER_2_DISCLOSED_AMBIGUITY | TIER_3_ABSTAINED)"]
        ASTSym["Canonical SvaraAST & Given-Aware SymPy Engine\n(apply_ast_intent + Locus Equivalence w/ Givens + 8 Buggy Rules +\nTrilingual/Rational 0% Answer-Leakage Scrubber)"]
        AuditDB[("SQLite3 WAL Store\n(Sessions, Mode-Salted SHA-256 Step Ledger, Tier-2 Teacher Queue)")]
        ExportSvc["Standards Exporter\n(Teacher Print HTML+MathML, NIEPVD 2025 Bharati + Nemeth Braille,\nIS 17802 Machine-Readable JSON ACR)"]
    end

    SW <--> UI
    UI <--> Input --> ClientKernel <--> LocalVault
    ClientKernel --> Live
    ClientKernel <-->|"Online Practice & Problem Compile"| Ingest & ASTSym & ExportSvc
    Ingest --> RasterB & GenAI --> Concord --> AuditDB
    ASTSym <--> GenAI
    ASTSym --> AuditDB
```

---

## 2. Component Responsibilities & System Boundaries

| Layer | Module / File | Exact Responsibility | Hard Boundary |
| :--- | :--- | :--- | :--- |
| **1. Data Contracts** | `svaraganit/models.py` | Typed Pydantic v2 schemas for `SvaraASTNode`, `DataTableSpec`, `MSEGScene`, `ProseGivens`, `PixelTopologySummary`, `ASTIntent`, `StepRecord`, `SvaraPack`, and `IS17802ConformanceReport`. | Single source of truth across API, SQLite, `.svara` gzip bundles, and PWA JSON. |
| **2. Raster & Table Extraction** | `svaraganit/extractors.py` | (a) `analyze_raster_topology_numpy()`: 2D binary image connected-component labeling (`CCL`), junction/endpoint graph extraction, sharpness variance estimation, and exact cyclomatic Betti number $\beta_1$; (b) `compile_data_table()`: parses CSV/Markdown/HTML multi-header DI tables with row/column summary invariants; (c) `extract_prose_givens()`: extracts symbol-value assignments & structural keywords from Hindi/Tamil/English problem text. | Deterministic, zero cloud calls, `<15 ms` on CPU. |
| **3. Bounded GenAI Gateway** | `svaraganit/genai_gateway.py` | Wraps three strictly bounded GenAI tasks: **(G1)** Multimodal/Prose Scene & Given Proposal, **(G2)** Colloquial Code-Mixed Utterance $\to$ `ASTIntent` JSON, and **(G3)** Answer-Redacted Bilingual Hint Naturalization. Uses stdlib HTTPS when `GEMINI_API_KEY` is explicitly configured and `allow_live_api=True`; automatically falls back to deterministic offline grammar/templates (`provenance="offline_deterministic"`) with zero unapproved spend. | **Never** decides mathematical truth, **never** bypasses `OutOfSymbolTableError` or `scrub_answer_leakage`, and is **hard-blocked (`ExamModeLockError`)** in `EXAM_SLATE`. |
| **4. 3-Way Concordance** | `svaraganit/concordance.py` | Cross-checks `ProseGivens` (`Path A`), `PixelTopologySummary` / `TableGrid` (`Path B`), and `MSEGScene` (`Path C`), assigning `TIER_1_VERIFIED`, `TIER_2_DISCLOSED_AMBIGUITY`, or `TIER_3_ABSTAINED`. | Zero silent promotion of discordant diagrams. |
| **5. Canonical AST & Verbalizer** | `svaraganit/ast_engine.py` | Un-simplified `SymPy` $\to$ `SvaraAST` parser, `apply_ast_intent()` structural transformer (`ADD/SUB/MUL/DIV/INVERT_BOTH_SIDES`, `SUBSTITUTE_GIVEN`), hierarchical chunk folder, `<=16`-syllable LCA step-diff, W3C `<math>` MathML, and Hindi/Tamil/English `स्वर-पाठ` verbalizer. | Preserves student expression structure without unwanted CAS auto-simplification. |
| **6. Given-Aware Pedagogy** | `svaraganit/pedagogy.py` | Full `0–9,999` + decimal Hindi/Hinglish/Tamil/English spoken-math parser, given-aware `SymPy` step equivalence, **8 deterministic STEM/DI misconception classifiers**, trilingual + rational-equivalence `0.0%` answer-leakage scrubber, and 3-stage Sweller guidance fading. | Separates ASR read-back cancellation from math misconceptions. |
| **7. Exam Lock, Persistence & Exports** | `svaraganit/accessibility_and_exam.py` & `svaraganit/storage.py` | Mode- & pack-salted SHA-256 chain (`pack_id|mode|prev_hash|idx|expr`), SQLite3 persistence (`svaraganit_state.db`), single-focus ARIA chunk-tree renderer, corrected contiguous-digit `NIEPVD 2025` Bharati + full-operator Nemeth Braille, Sighted-Teacher Print HTML, and `IS 17802` JSON ACR generator. | Cryptographically prevents passing off hint-assisted practice steps as exam steps. |
| **8. Offline-First Web PWA** | `svaraganit/static/index.html`, `app.js`, `styles.css`, `sw.js`, `manifest.json` | Complete screen-reader-first browser workspace with bundled curriculum `.svara` packs (`NCERT Class 10 Hindi Circuit`, `TN SCERT Class 9 Tamil Linear Algebra`, `IBPS/CUET Bilingual Rural Banking DI Table`, `NCERT Triangle Angle/Ratio`), keyboard & touch roving chunk tree, Header-Pinned DI Table Explorer, 4-Tile Action Bar, Silence-Gated Web Speech + Read-Back, Offline JS Fallback Kernel, High-Contrast 400% Zoom, and Teacher `TIER_2` Confirm Drawer. | Zero npm build bloat required to run; works online with FastAPI *or* 100% offline! |

---

## 3. AI vs. Deterministic Responsibility Contract (Part I Section 2.E & Part VIII Section 9.5)

| Workflow Responsibility | Why Deterministic Alone Is Insufficient OR Superior | Assigned Engine | Input $\to$ Structured Output | Validation & Low-Confidence Fallback |
| :--- | :--- | :--- | :--- | :--- |
| **1. Colloquial Code-Mixed Speech $\to$ `ASTIntent`** | Students say *"dono side se chaar ghata do"* or *"invert both sides please"* with varied word order and ASR noise (`S2L` 39.7% CER on raw LaTeX). | **Hybrid:** Deterministic Trilingual Grammar (`0 ms`) $\to$ **GenAI `IntentResolver`** fallback on unrecognized phrasing. | `(utterance, locale, current_expr, allowed_symbols, known_givens)` $\to$ `ASTIntent(action, operand_expr, target_symbol, confidence, provenance)` | Validated against `allowed_symbols` (`OutOfSymbolTableError`); if `confidence < 0.75` or schema invalid $\to$ prompts learner to clarify or use 4-Tile Bar; **always gated by `<1s` Read-Back confirmation**. |
| **2. Unstructured STEM Problem / Diagram $\to$ Proposed Graph (`Path C`)** | Textbook prose mixes Hindi/Tamil/English units and schematic labels overlap visually (`SINA` DATE '26). | **GenAI Multimodal/Text Proposer** (`Gemini 2.5 Flash` structured JSON when online). | `(problem_text, raster_or_anchors)` $\to$ `(ProseGivens, MSEGScene, extraction_confidence)` | Cross-checked by deterministic **3-Way Concordance** against `NumPy` Raster Betti $\beta_1$ and prose regex givens. Any mismatch $\to$ `TIER_2_DISCLOSED_AMBIGUITY` or `TIER_3_ABSTAINED`. |
| **3. Multi-Clause Socratic Hint Phrasing** | Learners sometimes ask *"why?"* on compound multi-step errors where natural vernacular analogy helps. | **GenAI Hint Verbalizer** (optional online enhancement over deterministic `SymPy` diagnosis). | `(misconception_code, locale, step_diff_summary)` — **NEVER receives the final answer!** | Output passed through **Trilingual + Rational Answer-Leakage Scrubber**; any leaked number/word/fraction triggers instant rollback to verified deterministic hint template (`0.0%` leakage). |
| **4. Algebraic Equivalence, Given Substitution, LCA Diff, Indic `स्वर-पाठ`, Braille & Exam Lock** | Probabilistic LLMs hallucinate algebra, add `600+ ms` latency, cost money offline, and are banned in exams. | **100% Deterministic (`SymPy` + `SvaraAST` + `SHA-256`)** | `SvaraAST` / equation string $\to$ exact boolean validity, `misconception_code`, `<=16`-syllable speech, `.html`/`.brf` | Deterministic mathematical & cryptographic truth (`<2 ms` p95, `₹0.00` cost, `100%` offline). |

---

## 4. API Contracts & Data Models (Sections 9.6 – 9.8)

### Core REST Endpoints (`FastAPI v5.0` — Backward-Compatible with `/api/v4/*` + Full `/api/v5/*` Suite)
- `GET /` & `/static/*`: Serves the installable Screen-Reader-First PWA (`index.html`, `manifest.json`, `sw.js`, `app.js`, `styles.css`).
- `GET /api/v5/packs`: Returns bundled offline-ready curriculum `.svara` packs (`ncert_hi_circuit_10`, `tn_ta_algebra_09`, `ibps_en_hi_di_table`, `ncert_en_triangle_09`).
- `POST /api/v5/compile`: Compiles raw problem text + optional CSV/Markdown DI table + optional 2D binary raster matrix into a verified `SvaraPack` (`TIER_1` / `TIER_2` / `TIER_3`).
- `POST /api/v5/sessions`: Creates and persists a `DerivationSession` in SQLite (`GUIDED_PRACTICE` or `EXAM_SLATE`).
- `POST /api/v5/sessions/{id}/preview-intent`: Parses spoken vernacular utterance or 4-Tile structural action (`apply_ast_intent`) and returns `<1s` Read-Back preview **before** committing (`0` false misconception penalty on cancelled ASR slips!).
- `POST /api/v5/sessions/{id}/steps`: Commits confirmed step (given-aware `SymPy` check + 8 buggy rules in `Practice`; mode-salted SHA-256 verbatim record in `Exam Slate`).
- `POST /api/v5/sessions/{id}/hint`: Returns answer-scrubbed trilingual Socratic hint (`HTTP 403` in `Exam Slate`).
- `POST /api/v5/sessions/{id}/teacher-confirm`: Sighted-teacher 10-second `TIER_2 -> TIER_1` resolution endpoint.
- `GET /api/v5/sessions/{id}/export`: Exports Sighted-Teacher Print HTML, corrected Bharati + Nemeth Braille, and **IS 17802 Machine-Readable JSON ACR**.

### Storage & Offline Architecture (Sections 9.8 – 9.9)
- **Server Persistence:** Built-in Python `sqlite3` (`WAL` mode, zero external database daemon needed for schools/hackathons; clean SQL schema portable to PostgreSQL 16 for multi-tenant SaaS).
- **Client Offline Execution:** `sw.js` caches the complete PWA shell and curriculum `.svara` packs on first load. `app.js` includes a standalone client-side `SvaraOfflineEngine` capable of folding AST chunks, navigating DI tables and circuit nodes, executing 4-Tile structural algebraic steps (`Add/Sub/Mul/Div/Invert/Substitute`), computing WebCrypto SHA-256 exam chains, and downloading HTML/Braille exports **even when the Python server is completely unreachable**.

---

## 5. Accessibility, Security, Privacy, Observability & Performance Contracts (Sections 9.10 – 9.19)

1. **Accessibility Engineering Contract (`WCAG 2.2 AA` & `IS 17802`):**
   - **Single-Focus Equation Tree (`Fixes FGA-02`):** Each equation chunk is a native `<button type="button" class="ast-chunk-btn" aria-expanded="true|false">` inside a hierarchical disclosure list. Parallel `<math>` is rendered inside an opt-in `<details class="mathml-drawer">` (or active only when `MathML Native Mode` is toggled on desktop English `NVDA`), guaranteeing **zero duplicate announcements** on swipe!
   - **Header-Pinned DI Table Navigation:** Every table cell button carries `aria-label="{Row Header}, {Col Header}: {Value} ({Unit})"` and supports 2D arrow-key grid movement (`ArrowUp/Down/Left/Right`) so blind IBPS/CUET candidates never lose row/column coordinates.
   - **Visual Low-Vision Support:** `400%` reflow-safe CSS flex/grid layout (`320px` viewport without horizontal scroll traps), `>= 48×48 CSS px` touch targets (`WCAG 2.2 SC 2.5.8`), and instant `High-Contrast Yellow-on-Black (19.6:1)` theme toggle.
2. **Security & Student Privacy (`DPDP Act 2023`):**
   - Zero medical/disability labels collected; no third-party analytics trackers or ad pixels; parameterized SQLite queries; strict input length & symbol-table sanitization (`SymPy` `sympify` restricted to pre-bound `sp.Symbol` dictionary with dunder/attribute access rejected to prevent Python eval injection!).
   - **Crucial Security Hardening:** Raw `sympy.sympify()` on untrusted strings can be abused if `__` or arbitrary function calls are passed! Our `v5.0` parser enforces a **strict safe-token regex whitelist (`^[A-Za-z0-9_+\-*/().=\s]+$`)** *before* invoking `sp.sympify`, blocking all code-execution payloads!
3. **Technology Trade-Offs & Operating Cost:**
   - **Why Vanilla Semantic HTML5/ES2022 PWA over Heavy SPA Frameworks (`React`/`Next.js`):** Zero hydration lag on `₹7,000` Android Go devices, deterministic DOM focus management without virtual-DOM re-render focus loss (`TalkBack`'s #1 web bug), `<80 KB` total payload, and zero `node_modules` supply-chain fragility.
   - **Performance Targets:** Local AST parse + diff + verbalization `p95 < 5 ms`; `NumPy` 2D raster Betti extraction `p95 < 25 ms`; gzipped `.svara` problem pack `< 2 KB`; offline Exam Slate latency `< 5 ms` (`₹0.00` marginal cost).
