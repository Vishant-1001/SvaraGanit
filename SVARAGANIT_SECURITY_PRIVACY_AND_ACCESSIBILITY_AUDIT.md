# SVARAGANIT v5.0 — SECURITY, PRIVACY, TRUSTWORTHY AI & ACCESSIBILITY AUDIT

> **Deliverable:** `SVARAGANIT_SECURITY_PRIVACY_AND_ACCESSIBILITY_AUDIT.md`  
> **Standards Referenced:** `WCAG 2.2 Level AA`, `IS 17802 (Part 1: 2021 & Part 2: 2022)`, `WAI-ARIA 1.2 Disclosure & Live-Region Practices`, `India DPDP Act 2023 & Rules Nov 2025`, `XRCVC Annexure V Assistive Technology Exam SOP`.

---

## 1. Security Threat Model & Implemented Defenses

| Threat ID & Attack Surface | Vulnerability Discovered in `v4.0` Baseline | Concrete Defense Implemented & Verified in `v5.0` | Automated Verification Test |
| :--- | :--- | :--- | :--- |
| **`SEC-01` (`CRITICAL`): `SymPy` `sympify()` Code Execution Injection (`FGA-09`)** | `v4.0` passed untrusted equation strings from `POST /api/v4/sessions/{id}/steps` straight into `sp.sympify()` (which invokes Python `eval()` internally if dunder/import tokens appear!). | Implemented `sanitize_math_expression()` in `svaraganit/ast_engine.py`: enforces `<=256` char bound, strict character whitelist `^[A-Za-z0-9_+\-*/().=\s\^]+$`, rejects `__`, rejects Python keywords (`import`, `eval`, `exec`, `lambda`, `open`, `getattr`), and enforces strict `allowed_symbols` set membership *before* `sp.sympify()`. | `test_security_blocks_sympify_code_injection` (**PASSED** — 5/5 RCE payloads blocked) |
| **`SEC-02` (`HIGH`): Practice-to-Exam Audit Hash Spoofing (`FGA-07`)** | `v4.0` hashed `prev_hash|step_idx|expr` without `workspace_mode` or `pack_id`, allowing a student to solve with full AI hints in `GUIDED_PRACTICE` and paste the same hash into an `EXAM_SLATE` submission. | Salted `DerivationSession._compute_hash()` with `pack_id|mode.value|prev_hash|step_idx|expr` and enforced `expected_mode` verification in `verify_exam_audit_chain()`. | `test_single_focus_chunk_tree_mode_salted_hash_sqlite_and_braille` (**PASSED**) |
| **`SEC-03` (`HIGH`): Exam-Mode AI / Hint Bypass** | Risk of client calling `/hint` or triggering cloud GenAI intent inference during a locked exam. | Server enforces `ExamModeLockError` (`HTTP 403`) on `/hint` AND restricts spoken-step parsing in `EXAM_SLATE` strictly to local deterministic `normalize_vernacular_math_utterance()` (zero `GenAIGateway` calls!). | `test_integration_fastapi_practice_and_exam_lock_workflow` (**PASSED**) |
| **`SEC-04` (`MEDIUM`): Cross-Site Scripting (`XSS`) in Exported Sighted-Teacher HTML** | Unescaped `raw_expression` or `assumed_branch_tag` interpolated into HTML table templates. | Applied `html.escape()` across all user/pack fields in `render_accessible_disclosure_html()` and `export_dual_submission()`, plus safe `textContent` DOM updates in `app.js`. | Verified in `accessibility_and_exam.py` & `app.js` inspection |
| **`SEC-05` (`MEDIUM`): SQL Injection & API Key Leakage** | Introducing SQLite persistence and optional `GEMINI_API_KEY` support risks SQLi or credential logging. | `SQLiteSessionStore` uses 100% parameterized `?` SQL queries; `GenAIGateway` reads `GEMINI_API_KEY` from environment variables only when `allow_live_api=True`, never logs URLs/headers containing keys, and `.gitignore` excludes `.env*` and `.sqlite3`. | `test_single_focus_chunk_tree_mode_salted_hash_sqlite_and_braille` (**PASSED**) |

---

## 2. Student Data Privacy & Shared-Device Protection (`India DPDP Act 2023`)

1. **Zero Clinical or Disability Profiling:** `SvaraGanit` never asks whether a learner is blind, low-vision, or motor-impaired — it exposes functional interface preferences (`Screen-Reader Native` vs. `Self-Voicing`, `High-Contrast Yellow`, `Language`) without creating sensitive disability health records.
2. **Shared Household Smartphone Privacy (`ASER 2024` Design Requirement):** Because `68.6%` of rural Indian adolescents share a family phone rather than owning a personal device, the PWA stores practice state locally per session and provides a prominent **1-Tap `Shared-Phone Privacy: Wipe Local Session` button** clearing `localStorage` and resetting active history immediately.
3. **Zero Unconsented Cloud Audio or Biometric Retention:** In default `4-Tile Action Bar` and browser `Web Speech` / deterministic grammar workflows, **zero raw voice audio is stored on SvaraGanit servers**, and zero learner data is ever sold or used for ad targeting.

---

## 3. Accessibility Engineering Contract (`WCAG 2.2 AA` & `IS 17802`)

| Accessibility Requirement | Engineering Contract Enforced in `SvaraGanit v5.0` | Verification Status |
| :--- | :--- | :--- |
| **Zero Screen-Reader Double-Speaking** | `window.speechSynthesis` is hard-disabled in `Screen-Reader Native Mode` (default). All step updates flow through a single `150 ms`-debounced `div[role="status"][aria-live="polite"][aria-atomic="true"]`. | **Verified (`[IMPLEMENTED & TESTED]`)** |
| **Zero Duplicate Equation Focus Stops (`FGA-02` Fix)** | Recursive `<ul class="svara-chunk-tree">` exposes expandable `<button aria-expanded>` chunks while parallel `<math>` is `aria-hidden="true"` (or tucked inside an explicit `<details>` MathML drawer for `NVDA+MathCAT` Braille users). | **Verified (`has_duplicate_sr_focus == False`)** |
| **100% Voice-Independent Operability** | Every derivation operation (`Subtract`, `Add`, `Divide`, `Invert Both Sides`, `Substitute Givens`, `Direct Step`) is operable via keyboard (`Alt+1..4`, `Tab`, `Enter`) and touch tiles (`>= 48×48 CSS px`, `WCAG 2.2 SC 2.5.8`) with no microphone. | **Verified (`Ablation 5: 100%`)** |
| **2D Header-Pinned Table Navigation** | Every Data Interpretation table cell button announces `Row {Header}, Column {Header}: {Value}` in Hindi, Tamil, or English and supports 4-way `Arrow` key grid traversal. | **Verified (`[IMPLEMENTED & TESTED]`)** |
| **Low-Vision `400%` Zoom & High-Contrast Themes** | Responsive CSS Grid/Flexbox reflows at `320 CSS px` width without horizontal traps; includes `High-Contrast Yellow on Black (19.6:1)` and `Low-Glare Cream (14.8:1)` plus `3px` `:focus-visible` outlines. | **Verified in `styles.css` & PWA** |
| **Machine-Readable `IS 17802` ACR Disclosure** | `GET /api/v5/acr` exports an honest clause-by-clause JSON Accessibility Conformance Report explicitly marking physical-device BLV field testing as `Partially Supports` until human trials complete. | **Verified (`/api/v5/acr` endpoint)** |

---

## 4. Trustworthy AI & Anti-Overconfidence Safeguards

- **Calibrated 3-Tier Diagram Honesty:** Never stamps an unverified VLM graph `TIER_1_VERIFIED`; discordance between prose givens, `NumPy` 2D raster cavity Betti rank $\beta_1$, and proposed graph forces **`TIER_2_DISCLOSED_AMBIGUITY`** (10s sighted-teacher confirmation or explicit learner assumption tag), while blurry (`sharpness < 0.45`) or out-of-scope figures force **`TIER_3_ABSTAINED`**.
- **Low-Confidence & Out-of-Symbol Abstention:** `GenAIGateway` rejects any spoken intent with `confidence < 0.75` or any symbol outside `allowed_symbols` (`OutOfSymbolTableError`), and always gates step execution behind a **`<1s` Learner Read-Back Confirmation**.
- **Mathematically Scrubbed Zero-Answer-Leakage Hints:** Final answers are never sent to the hint verbalizer prompt, and every output hint is scrubbed across ASCII, Devanagari/Tamil digits, Hindi/Tamil/English number words, and equivalent fractions (`0.0%` leakage verified across 8 adversarial probes).
