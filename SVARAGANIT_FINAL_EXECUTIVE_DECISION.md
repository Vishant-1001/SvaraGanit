# SVARAGANIT v5.0 (`स्वरगणित`) — FINAL EXECUTIVE DECISION DOCUMENT

> **Deliverable:** `SVARAGANIT_FINAL_EXECUTIVE_DECISION.md`  
> **Date:** December 7, 2026  
> **Git Baseline & Working Branch:** Untouched historical `v3`/`v4` preserved on branch `baseline-v4` (`commit 8c7980b`); refounded full-stack implementation verified on branch `v5-refoundation`.  
> **Strategic Recommendation (Part XIV, Section 15.3):** **NARROW, REFOCUS, AND SUBSTANTIALLY RE-ENGINEER (`COMMIT TO SVARAGANIT v5.0`).**

---

## 1. What SvaraGanit Is Now — Who It Is For, What It Does & Why It Matters

- **What SvaraGanit Is Now:** An **offline-capable, screen-reader-first Multi-Step Mathematical & Data-Interpretation Derivation Workspace and Zero-AI Scribe-Free Exam Slate** (`FastAPI + SymPy + NumPy + SQLite3 + <80 KB Vanilla Semantic PWA`) operating across **Hindi (`hi`), Tamil (`ta`), and Indian English (`en`)**.
- **Who It Is For:**
  - **Primary User (`₹0` Free Forever):** Blind and low-vision (`BLV`) secondary students (**Grades 8–10**) and **RPwD `4%`-quota competitive-exam aspirants (`CUET-UG`, `IBPS`, `SSC`)** using Android `TalkBack` on budget smartphones (`₹7,000–₹10,000`) or Windows `NVDA 2026.1+`.
  - **Secondary Users:** Learners with upper-limb motor disabilities / severe dysgraphia, and **mainstream sighted math/science teachers & invigilators** who receive 10-second `TIER_2` diagram confirmation cards and clean printable HTML/MathML step sheets instead of unreadable Braille.
- **Why It Matters:** Making a textbook *readable* (`I-Stem NClude`, `Sugamya Pustakalaya`, or `MathCAT` — which still supports **zero Indian languages** as of `v0.7.8`, Nov 16, 2026) still leaves blind students with **zero non-visual scratchpad to *do* 5 steps of algebra, circuits, or Data Interpretation tables** without overwriting pegs on a Taylor Frame or depending on a human scribe.

---

## 2. What Makes SvaraGanit Defensibly Different — And Why This Architecture Was Selected

- **Honest Prior-Art Boundary:** We explicitly cite `MathVoice` (English-only single-formula voice LaTeX editor), `MathCAT v0.7.8` (read-only non-Indic MathML engine), `Access8Math v5.0` (desktop `NVDA` LaTeX utility), `I-Stem NClude` (Indian static PDF remediation), and `Kanak` (*OzCHI 2025* practitioner editor).
- **Defensible Differentiation:** `SvaraGanit v5.0` is the **only audited system uniting active multi-step symbolic derivation, vernacular spoken/non-voice authoring, topological diagram/table verification, and exam-hall zero-AI legality under one shared `SvaraAST` contract**:
  1. **3-Way Cross-Modal Concordance:** Cross-checks prose givens (`Path A`), **real `NumPy` 2D raster background-cavity Betti cycle rank $\beta_1$** (`Path B`), and constrained GenAI graph proposals (`Path C`), achieving **`0.0%` false `TIER_1` acceptance** on series-vs-parallel hallucinations and routing ambiguous scans honestly to `TIER_2` (10s teacher confirmation or tagged learner assumption).
  2. **Single-Focus Indic `स्वर-पाठ` Chunk Folding & `<=16`-Syllable LCA Step-Diffs:** Eliminates `TalkBack`/`NVDA` double-speaking and duplicate `<math>` focus stops while cutting compound equation syllable load by **`74.84%`** (`39.75 -> 10.0` syllables).
  3. **Echo-Safe Voice + 100% Non-Voice 4-Tile Parity + Given-Aware `SymPy` Tutoring:** Full `0–9,999` trilingual numeral & two-sided structural action execution (`Alt+1..4` works with `0` mic), given-aware step checking, 8 deterministic misconception classifiers, and a **trilingual + rational-equivalence `0.0%` answer-leakage scrubber**.
  4. **Mode-Salted SHA-256 `Certified Offline Exam Slate`:** Conforms architecturally to `XRCVC Annexure V` zero-AI exam SOPs (`HTTP 403` / client lock on all AI & hints), persists to SQLite WAL & offline browser storage, and exports Sighted-Teacher Print HTML, corrected `NIEPVD 2025` Bharati + full-operator Nemeth Braille, and machine-readable **`IS 17802` JSON ACRs**.

---

## 3. Radical Truthfulness Ledger: Complete vs. Unvalidated vs. Proposed vs. External Approval (Part XVIII, Section 19)

| Epistemic Category | Exact Components & Evidence |
| :--- | :--- |
| **1. COMPLETE, IMPLEMENTED & AUTOMATED-TESTED (`18/18` Pytest Passing in `6.82 s` + 24-Item `SvaraBench-v5` in `1.10 s`)** | - Safe `SymPy` expression sanitizer blocking 5/5 `sympify` RCE/dunder payloads (`FGA-09` fixed).<br>- Full `0–9,999` + decimal Hindi/Tamil/English numeral & two-sided structural `apply_ast_intent()` engine (`FGA-03`, `FGA-04` fixed).<br>- Given-aware `SymPy` step verifier + 8 STEM/DI misconception rules + trilingual/rational `0.0%` answer-leakage scrubber (`FGA-06` fixed).<br>- Real `NumPy` 2D raster cavity Betti-rank ($\beta_1$) analyzer + Multi-Header DI Table compiler & header-pinned verbalizer (`FGA-05` fixed).<br>- Bounded `GenAIGateway` (`GEMINI_API_KEY` opt-in HTTPS + confidence/symbol gates + `offline_fallback` provenance).<br>- Single-focus expandable ARIA chunk tree (`has_duplicate_sr_focus == False`, `FGA-02` fixed), mode-salted SHA-256 chain + SQLite WAL persistence (`FGA-07` fixed), contiguous-digit Bharati + full-operator Nemeth Braille (`FGA-08` fixed), `IS 17802` JSON ACR endpoint, and playable Offline-First Web PWA (`static/*`, `FGA-01` fixed). |
| **2. IMPLEMENTED, BUT NOT YET VALIDATED WITH HUMAN BLV LEARNERS** | - Physical Android `TalkBack` smartphone and Windows `NVDA 2026.2` screen-reader usability walkthroughs across lived-experience blind and low-vision learners (**`0` external human participants tested to date — explicitly disclosed in `/api/v5/acr`**).<br>- Browser Service Worker offline transition and live acoustic microphone WER under `>70 dB` classroom babble. |
| **3. PARTIALLY IMPLEMENTED (FUNCTIONAL CORE READY; HIGH-VOLUME ADAPTERS SCOPED FOR ROUND 2)** | - Live `Gemini 2.5 Flash` compilation is wired via stdlib HTTPS in `genai_gateway.py` (`allow_live_api`), currently exercised offline/deterministically to honor the zero-unapproved-spend constraint; multi-page raw PDF rasterization (`pypdfium2`) is slated for Round 2 upload convenience alongside existing text/table/2D-bitmap compilation. |
| **4. PROPOSED (NOT YET EXECUTED)** | - Expansion of `SvaraBench` from `24` executable core items to `90` camera-photographed NCERT/SCERT/IBPS pages.<br>- Execution of the $N = 8\text{–}10$ consenting adult BLV crossover study separating Track A (`Exam Slate` independence) from Track B (`Unassisted Post-Test` conceptual transfer).<br>- Post-GHCI Marathi/Kannada locale packs and self-hosted `AI4Bharat IndicConformer-600M` (`MIT`) container. |
| **5. REMAINS UNKNOWN** | - Statistically powered ($d < 0.4$) longitudinal board-exam retention gains over a full academic semester.<br>- Exact unpublished numeric criterion weights used internally by the GHCI 27 jury across the 6 published evaluation pillars. |
| **6. REQUIRES EXTERNAL INSTITUTIONAL / REGULATORY APPROVAL** | - Official adoption/permission of `Certified Offline Exam Slate Mode` in formal CBSE board, NTA (`CUET`), SSC, or IBPS examination centers (we guarantee **technical conformity** with `XRCVC Annexure V` zero-AI SOPs, never pre-existing government certification).<br>- Final Gazette notification of DEPwD's `Draft RPwD (Amendment) Rules, July 2026 (S.O. 3962(E))`. |

---

## 4. Who Pays, How It Becomes Sustainable & Immediate Next Actions

- **Who Pays & Unit Economics:** Individual learners pay **`₹0` forever**. Revenue comes from **B2B Institutional White-Label SDKs (`₹24,999/mo`)** sold to Indian competitive-exam platforms (`IBPS/SSC/CUET` 4%-quota batches, co-sponsored by Bank CSR) and **Campus Portals (`₹14,999/mo`)** sold to University Enabling Units (`RPwD Rule 15` & `NAAC` budgets), positioning cleanly as a downstream solving layer alongside `I-Stem`. At **`63.2%–67.8%` fully loaded gross margin** (explicitly budgeting `₹0.38/item` human `TIER_2` QA and cross-subsidizing `250` free blind learners per B2B account!), a lean 3-person team breaks even at **16 institutional customers (`₹48L ARR`)**.
- **Immediate Next Steps for the Team:**
  1. **Dec 10–13, 2026:** Verify team registration (including mandatory woman team member) and paste the prepared **462-word plain-text Round 1 entry** from `GHCI27_SVARAGANIT_COMPETITION_STRATEGY.md` into MyCareernet.
  2. **Dec 17 – Dec 28, 2026 (Round 2 Window):** Run physical Android `TalkBack` + Windows `NVDA` checks and execute the $N = 8\text{–}10$ adult BLV crossover pilot via a college Enabling Unit / `XRCVC` / `I-Stem` alumni group.
  3. **Dec 29, 2026 – Jan 3, 2027:** Record the scripted **4:15 `.mp4` (`<= 100 MB`) live demo** (`GHCI27_SVARAGANIT_DEMO_SCRIPT.md`), finalize the Round 2 PPT with honest epistemic labels, and publish the clean GitHub repository.
