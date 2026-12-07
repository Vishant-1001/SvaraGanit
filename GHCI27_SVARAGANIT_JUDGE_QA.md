# GHCI 27 — SVARAGANIT v5.0 (`स्वरगणित`) TOUGH JUDGE Q&A BANK

> **Deliverable:** `GHCI27_SVARAGANIT_JUDGE_QA.md`  
> **Principle:** Every answer leads with hard technical, legal, or competitive evidence — zero hand-waving, zero inflated claims, and explicit separation of tested engineering vs. planned human studies.

---

### Q1. *"MathVoice (`mathvoice.app`) already lets blind students edit equations by voice, and MathCAT is built into NVDA 2026.1. Why isn't SvaraGanit reinventing the wheel?"*
- **Direct Answer:** We tested and cite both directly. First, as of **`MathCAT v0.7.8` (released Nov 16, 2026)**, `MathCAT` supports 15 languages for **read-only** MathML speech and **still supports ZERO Indian languages** (no Hindi, Tamil, Marathi, or Kannada). Second, **`MathVoice` is an English-only, single-formula syntactic LaTeX editor** (*"change denominator to n"*) — it has no `SymPy` mathematical equivalence engine, no awareness of problem givens or schematic topology, no multi-step derivation ledger with `<=16`-syllable step-diffs, no Data Interpretation table navigator, and no offline zero-AI exam slate. `SvaraGanit` leverages standard W3C `<math>` so desktop English `NVDA+MathCAT` users keep full refreshable Braille support, while solving the end-to-end **vernacular multi-step solving and scribe-free exam workflow** neither tool addresses.

---

### Q2. *"What about I-Stem (`istemai.com`) in India or codemantra? Don't universities already use I-Stem to convert STEM PDFs?"*
- **Direct Answer:** Yes — and that distinction is central to our strategy. `I-Stem NClude` and `codemantra` remediate inaccessible PDFs into **static, read-only accessible documents** (`Word` / `HTML+MathML`). Once `I-Stem` makes a Class 10 physics worksheet or IBPS mock paper *readable*, the blind student still faces the **"doing mathematics" wall**: how do you work out 5 steps of algebra or fractions without overwriting pegs on a Taylor Frame or dictating to a human scribe? `SvaraGanit` sits **downstream as an ecosystem complement** — importing problems and giving the learner an eyes-free derivation scratchpad, answer-blind `SymPy` misconception hints, and a zero-AI exam slate.

---

### Q3. *"Where is Generative AI actually essential here? Couldn't this just be a deterministic SymPy + regex app?"*
- **Direct Answer:** Pure deterministic software fails at **two open-world boundaries**, and pure GenAI fails at **mathematical truth** — which is why our neuro-symbolic split is strictly bounded:
  1. **Where Deterministic Software Fails (GenAI's Job):** Real textbook STEM problems mix unstructured Hindi/Tamil/English prose with raster diagrams, and students speak colloquial code-mixed phrases outside rigid command grammars. Our `GenAIGateway` (`Gemini 2.5 Flash` structured JSON) proposes diagram node-edge graphs (`Path C`), extracts open-phrased givens, and resolves colloquial speech into typed `ASTIntent` JSON.
  2. **Where GenAI Fails (Deterministic Engine's Job):** Frontier VLMs score `<20%` on fine-grained diagram grounding (`Math Blind`, *ICLR 2026*) and unconstrained speech-to-LaTeX suffers `39.7%` CER (`S2L`, *ICLR 2026*). Therefore, **every GenAI proposal is gated deterministically** by our `NumPy` 2D Raster Betti Cycle-Rank ($\beta_1$) Concordance Verifier, strict `OutOfSymbolTableError` symbol whitelisting, `<1s` Learner Read-Back confirmation, given-aware `SymPy` verification, and our trilingual + rational-equivalence answer-leakage scrubber.

---

### Q4. *"What happens when your AI encounters a smudged textbook diagram or an unsupported biology/optics figure?"*
- **Direct Answer:** It **never silently guesses**. Our 3-Way Concordance Verifier enforces three explicit tiers:
  - **`TIER_1_VERIFIED`:** Prose givens (`Path A`), `NumPy` 2D raster cavity Betti rank $\beta_1$ (`Path B`), and proposed graph (`Path C`) all agree (`0.0%` false-Tier-1 acceptance on adversarial series-vs-parallel swaps in `SvaraBench-v5`).
  - **`TIER_2_DISCLOSED_AMBIGUITY`:** Prose givens verify, but a smudged wire causes `Path B` vs. `Path C` Betti mismatch. The UI blocks untagged solving, announces the exact ambiguity, and offers either a **10-second Sighted-Teacher Confirmation Card** or a **Solo Learner Explicit Assumption Tag (`[Assumed_Parallel_Branch]`)** printed clearly on the exported grading sheet.
  - **`TIER_3_ABSTAINED`:** Blurry scans (`sharpness < 0.45`) or out-of-scope freeform diagrams (biology, ray optics) trigger immediate honest abstention.

---

### Q5. *"Indian board and competitive exams (CBSE, CUET, IBPS, UPSC) ban AI tools during tests. Doesn't training a blind student on an AI workspace hurt them on exam day?"*
- **Direct Answer:** That exact regulatory catch (`CBSE CwSN Computer Rules` & `XRCVC Annexure V Assistive Technology Exam SOP`, which explicitly mandate disabling spell-check, predictive text, and AI assistants) drove our dual-mode architecture. Switching to **`Certified Offline Exam Slate Mode`** enforces a **hard state and HTTP `403` lock (`ExamModeLockError`)** disabling all GenAI endpoints, hints, and `SymPy` validity grading while keeping the **exact same eyes-free structure-chunk AST navigator and 4-Tile/voice syntactic derivation ledger** working 100% offline, sealed by a **mode- & pack-salted SHA-256 hash chain** so practice steps can never spoof exam steps. *(Note: We claim technical conformity with XRCVC's zero-AI SOP, not pre-existing official board certification, which each institution/board grants per exam.)*

---

### Q6. *"Won't voice dictation fail in a noisy 45-student Indian classroom or cause TalkBack to echo into the microphone?"*
- **Direct Answer:** We engineered two safeguards specifically for that reality:
  1. **Zero-Mic Parity (`4-Tile Structural Action Bar`):** 100% of derivations (`Subtract/Add Both Sides`, `Divide/Multiply Both Sides`, `Invert Both Sides`, `Substitute Givens`) execute via big `>=48px` touch tiles or `Alt+1..4` keyboard shortcuts with the microphone unplugged (`Ablation 5`: `100%` completion with zero mic).
  2. **Echo-Safe Voice Gate:** In `Screen-Reader Native Mode`, browser `window.speechSynthesis` is hard-disabled (`0` voice collisions), and tapping `Speak Step` enforces a **`200 ms` post-TalkBack settle delay + `35 ms` `880 Hz` ready pip** followed by a **`<1s` Read-Back Confirmation Gate** so ASR noise slips are discarded before `SymPy` ever logs a misconception.

---

### Q7. *"Have you actually tested this with real blind students yet?"*
- **Direct Answer:** **Not yet — 0 external human participants have been run to date, and we state that explicitly in our IS 17802 Accessibility Conformance Report (`/api/v5/acr`).** What *is* verified and reproducible today in our repository (`18/18` passing `pytest` tests + 24-item `SvaraBench-v5`) is mathematical correctness, `0.0%` trilingual/fractional answer leakage, `0.0%` false-Tier-1 circuit swaps, `74.84%` compound-equation syllable reduction (`39.75 -> 10.0` syllables), single-focus ARIA DOM semantics, and offline PWA functionality. We have prepared a full counterbalanced crossover protocol ($N = 8\text{–}10$ consenting adult BLV `TalkBack`/`NVDA` learners) separating **Track A Pure Accessibility (`Exam Slate`)** from **Track B Unassisted Post-Test Conceptual Transfer** for the Round 2 window.

---

### Q8. *"If the app is free forever for blind students, who pays and why won't your unit economics collapse?"*
- **Direct Answer:** Offline practice, 4-Tile derivations, and Exam Slate mode run locally at **`₹0.00` marginal cloud cost**, and even online GenAI-assisted compilation costs just **`₹0.66/problem` fully loaded** (including `₹0.28` Gemini Flash + `₹0.38` human `TIER_2` QA!). We sell white-label B2B Embed SDKs (`₹24,999/mo`) to **Indian competitive-exam platforms (`IBPS/SSC/CUET` 4%-quota batches, often co-funded by Bank CSR)** and Campus Portals (`₹14,999/mo`) to **University Enabling Units (`RPwD Rule 15` & `NAAC` budgets)**. That yields a **`63.2%–67.8%` fully loaded gross margin** even while each B2B institution cross-subsidizes **250 free community blind learners**, reaching lean team break-even at just **16 institutional customers**.
