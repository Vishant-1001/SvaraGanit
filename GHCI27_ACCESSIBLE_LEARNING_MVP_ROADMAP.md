# GHCI 27 HACKATHON (TRACK 2) — MVP EXECUTION ROADMAP & LIVE DEMO STRATEGY

> **Document ID:** `GHCI27_ACCESSIBLE_LEARNING_MVP_ROADMAP.md`  
> **Verified GHCI 27 Timeline (`AL02`):** Reg Deadline Dec 10, 2026 (1:29 PM IST) · Round 1 Idea Dec 11–13, 2026 (≤500 words plain text) · Shortlist Dec 16, 2026 · Round 2 Prototype Dec 17, 2026 – Jan 3, 2027 (PPT + 3–5 min MP4 ≤100 MB + GitHub repo) · Finalists Jan 11, 2027 · Grand Finale Live Pitch Jan 20, 2027 (KTPO, Bengaluru)  
> **Cross-References:** [GHCI27_ACCESSIBLE_LEARNING_FINAL_PRODUCT_SPEC.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_FINAL_PRODUCT_SPEC.md) · [GHCI27_ACCESSIBLE_LEARNING_TECHNICAL_ARCHITECTURE.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_TECHNICAL_ARCHITECTURE.md) · [GHCI27_ACCESSIBLE_LEARNING_EVALUATION_PLAN.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_ACCESSIBLE_LEARNING_EVALUATION_PLAN.md)

---

## 1. Strict MVP Scope Partitioning (17-Day Sprint Discipline)

| Category | Exact Scope for Jan 3, 2027 Submission | Rationale |
|---|---|---|
| **1. Essential Working Features (100% Real Code & Live AI Inference)** | • **Stage 1 Compiler:** Real PDF/image upload $\to$ watermark/table clean (`Docling`) + Set-of-Mark `OpenCV + OCR + Gemini 2.5 Flash` $\to$ `SymPy`/`Z3` invariant verifier across **4 STEM classes** (*Linear/Quadratic Algebra, Triangle/Circle Geometry, DC Series-Parallel Circuits, Mirror/Lens Ray Diagrams*) + Data Tables.<br>• **Stage 2 Explorer:** `TalkBack`/`NVDA`-compatible PWA with **Structure-Sense AST Folding**, **Dynamic Pause Prosody (`Hindi`, `Tamil`, `English`)**, **Discrete `MSEG` Node-Hopping + WebAudio Stereo Pan/Pitch**, and **`Screen-Curtain` Judge Mode**.<br>• **Stage 3 Scratchpad:** Real voice/text step input (`Hindi`, `Tamil`, `Hinglish`, `English`) $\to$ Read-Back ASR Gate $\to$ `SymPy` equivalence & 18-rule misconception classifier $\to$ Answer-Blind Faded Hint + **Concise Acoustic Step-Diff**.<br>• **Stage 4 Offline & Dual Export:** Working `<120 KB` `.svara` offline `IndexedDB` mode (`@cortex-js` local CAS) + live **Sighted-Teacher KaTeX PDF** & **ASCII-Nemeth `.BRF`** download. | Demonstrates 100% of the central technical & pedagogical innovation live on real Indian STEM materials. |
| **2. Transparently Scoped / Deferred Features** | • Marathi & Kannada UI strings included, with deep spoken-math phonetic tuning focused first on **Hindi, Tamil, and Hinglish/English** for Round 2 benchmark rigor.<br>• Multi-tenant publisher Stripe billing UI mocked cleanly as a static admin preview tab (explicitly labeled `[B2B Batch Dashboard Preview]`); core CLI/API batch PDF compiler is 100% real.<br>• Hardware refreshable Braille HID driver deferred (we export standard `.BRF` files testable in `NVDA`/`BrailleBlaster`). | Keeps engineering focused on high-precision neuro-symbolic STEM accessibility rather than SaaS boilerplate. |

---

## 2. Team Roles (3–4 Person Team, ≥1 Woman Mandatory per `AL02`)

- **Member 1 (Multimodal CV & Symbolic Compiler Lead):** `Docling` PDF/table cleaner, `OpenCV` primitive/junction detector, Set-of-Mark VLM prompt pipeline, `SymPy`/`Z3` geometry/circuit/optics invariant verifiers, and calibrated abstention logic.
- **Member 2 (Math AST, Vernacular NLP & Misconception Lead):** Code-mixed Hindi/Tamil spoken-math-to-AST parser, `SymPy` + `@cortex-js` step-equivalence & 18-rule buggy-transformation classifier, answer-redacted Socratic hint verbalizer, and 3-stage Sweller guidance fading.
- **Member 3 (Accessible HCI, Audio Prosody & Offline PWA Lead):** `Next.js 15` WCAG 2.2 AAA / `TalkBack` / `NVDA` ARIA-Tree interface, AST Structure-Sense chunk folder, WebAudio stereo pan/pitch + dynamic operator-pause TTS sequencer, offline `IndexedDB` `.svara` engine, and Dual PDF/`.BRF` exporter.
- **Member 4 (Evaluation, Curriculum Curation & User Pilot Lead):** Assembling the 120-item `SvaraBench` (NCERT Hindi, TN SCERT Tamil, CUET/IBPS Quant), running `TalkBack` / `MathCAT` / raw-`GPT-4o` baselines & 4 ablations, coordinating ethical adult BLV pilot sessions, and producing the Round 2 PPT & `<100 MB` `.mp4` video.

---

## 3. Day-by-Day Execution Schedule (Dec 4, 2026 – Jan 20, 2027)

### Phase 1: Pre-Submission & Round 1 Idea Submission (Dec 4 – Dec 13, 2026)
- **Dec 4 – Dec 8:** Complete MyCareernet registration & team formation before **Dec 10, 1:29 PM IST** (`AL02`). Download official NCERT Class 9–10 *Ganit*/*Vigyan* (Hindi) and TN SCERT Class 9–10 *Kanitham*/*Ariviyal* (Tamil) PDFs; verify baseline `TalkBack` failures on 10 sample diagrams/equations.
- **Dec 9 – Dec 11:** Prototype 50-line `SymPy` step-diff + `OpenCV+Gemini+Z3` circuit check on 3 NCERT Electricity figures to cite concrete preliminary prototype evidence. Draft surgical **≤500-word Round 1 Portal Submission** (plain text, zero PDFs).
- **Dec 11 – Dec 13:** Team Lead submits Round 1 entry on MyCareernet.
- **Dec 14 – Dec 16:** Annotate ground-truth `MSEG` JSONs for the 120 `SvaraBench` problems (`30 dev / 90 held-out test`) and reach out to Bengaluru/Mumbai college disability cells & BLV competitive-exam groups to schedule late-December pilot slots.

### Phase 2: Round 2 Prototype Build & Validation Window (Dec 17, 2026 – Jan 3, 2027 — 17 Days)
- **Days 1–4 (Dec 17–20) — `MSEG` Schema & Neuro-Symbolic Compiler:** Implement `MSEG` TypeScript/Pydantic schema, `Docling` watermark/table cleaner, Set-of-Mark `OpenCV` + `Gemini 2.5 Flash` diagram extractor, and `SymPy`/`Z3` verifiers for triangles/circles, DC circuits, and mirror/lens diagrams + blurry-input abstention.
- **Days 5–8 (Dec 21–24) — Accessible Audio-Structural Scratchpad:** Build `Next.js` ARIA-Tree PWA, Algebraic Structure-Sense AST folding, Dynamic Operator-Pause TTS sequencer (`hi-IN`, `ta-IN`, `en-IN`), WebAudio node-hop sonification, and `Screen-Curtain` blackout toggle. Test live on physical ₹7,000 Android phone with `TalkBack` + Windows laptop with `NVDA`.
- **Days 9–11 (Dec 25–27) — Vernacular Voice-to-AST & Answer-Blind Tutor:** Wire Whisper/Sarvam + Android STT $\to$ code-mixed Hindi/Tamil spoken-math parser $\to$ Read-Back confirmation $\to$ `SymPy` 18-rule misconception classifier + answer-redacted faded hint generator + offline `@cortex-js` fallback + Dual Teacher PDF / `.BRF` export.
- **Days 12–14 (Dec 28–30) — Rigorous Benchmarking & Pilot Sessions:** Execute automated `SvaraBench` (90 held-out items) across Baselines `B1`–`B4` + 4 Ablations; conduct counterbalanced crossover sessions with adult BLV screen-reader users + separate screen-curtain cohort (`EVALUATION_PLAN.md`), logging 48-hour retention check on Dec 30–Jan 1.
- **Days 15–16 (Dec 31 – Jan 1) — Clean-Room Reproducibility, PPT & Video:** Verify 1-command repo setup (`docker compose up` / `uv sync && pnpm dev`), finalize Round 2 PPT covering all 6 required MyCareernet sections (`AL02`), and record crisp **4-minute `.mp4` (`<70 MB`, 1080p, captioned + screen-reader audio clearly mixed)**.
- **Day 17 (Jan 2 – Morning Jan 3):** Team Lead uploads PPT, `.mp4` video, and accessible GitHub link ahead of the **Jan 3, 2027** deadline.

### Phase 3: Grand Finale Preparation (Jan 11 – Jan 20, 2027 — KTPO, Whitefield, Bengaluru)
- Bring two physical low-cost Android phones preloaded with `TalkBack` + offline `.svara` packs (immune to KTPO conference Wi-Fi congestion!), printed Sighted-Teacher LaTeX homework sheets, and embossed/simulated `.BRF` outputs so judges can experience **`Screen-Curtain` eyes-free STEM problem solving** firsthand on stage!

---

## 4. The 8-Part High-Impact Live Demonstration Script (4 Minutes, Zero Precomputed Tricks)

1. **0:00 – 0:30 | Real Problem & Real Courseware Failure (`Baseline B1 & B3`):**
   - Open an actual **NCERT Class 10 Hindi *Vigyan* (Ch. 11 Electricity) PDF page** containing a mixed Series-Parallel Resistor Diagram ($R_1 = 4\,\Omega$ in series with $R_2 = 6\,\Omega \parallel R_3 = 12\,\Omega$, $V = 12\,\text{V}$) on an Android phone running `TalkBack`.
   - Judges hear `TalkBack` read broken watermark text and say *"Unlabeled Image"*, then see raw VLM chat (`B3`) misread the parallel junction AND blurt out the final current (`1.5 A`), spoiling learning!
2. **0:30 – 1:15 | Central Neuro-Symbolic Compilation (`MSEG` + `Z3` Verification):**
   - Snap/upload the exact Hindi NCERT page into `SvaraGanit`. Show `OpenCV` structural anchors + `Gemini 2.5 Flash` proposal passing the **`SymPy`/`Z3` Circuit Topology Gate (`VERIFIED — 0 dangling nodes`)** in ~4 seconds, saving an `82 KB` offline `.svara` pack.
3. **1:15 – 2:30 | Complete Eyes-Free Workflow (`Screen-Curtain ON`):**
   - **Turn the screen pitch black (`Curtain Mode`)** so judges experience what a blind student hears:
     - Swipe right across the verified diagram: hear stereo-panned tones + crisp Hindi node navigation (*"बैटरी 12 वोल्ट -> संधि A से दो समानांतर शाखाएँ: शाखा 1 में R2 = 6 ओम, शाखा 2 में R3 = 12 ओम -> संधि B पर मिलती हैं"*).
     - **Deliberate Student Misconception:** Speak in Hindi/Hinglish: *"R2 और R3 को सीधा जोड़ो: 6 जमा 12 बराबर 18 ओम"* (classic series-instead-of-parallel error!).
     - Hear Read-Back (`<1s`), then hear `SymPy` catch `PARALLEL_SUM_MISCONCEPTION` and deliver an **Answer-Blind Hindi Socratic Hint** (*"ध्यान दें: संधि A पर धारा दो रास्तों में बँट रही है। समानांतर शाखाओं में हम सीधा जोड़ते हैं या व्युत्क्रम 1/R जोड़ते हैं?"*) — **zero answer leaked!**
     - Speak the corrected step (*"एक बटा छह जमा एक बटा बारह"*); hear the **Concise 7-Word Acoustic Step-Diff** (*"जुड़कर बना: एक बटा चार; पलटने पर R_p बराबर 4 ओम"*).
4. **2:30 – 3:15 | Offline Resilience & Mainstream Classroom Export:**
   - Toggle **Airplane Mode ON** live: solve the final step ($R_{\text{total}} = 4 + 4 = 8\,\Omega$, $I = 12/8 = 1.5\,\text{A}$) **100% offline** via local `@cortex-js` CAS + native Hindi TTS, then tap **Export Homework** to display the sighted teacher's clean **LaTeX PDF** side-by-side with the **Nemeth `.BRF` Braille file**!
5. **3:15 – 4:00 | Challenging Edge Case, Failure Recovery & Benchmark Proof:**
   - Upload a deliberately **torn/motion-blurred circuit photo** where one resistor value and wire junction are smeared: watch `Z3` flag `TOPOLOGY_UNSAT`, play the double-chime warning earcon, and **honestly abstain** (*"निचली शाखा अस्पष्ट है — अनुमान नहीं लगाया गया"*) instead of hallucinating! Close on reproducible `SvaraBench` & pilot before/after metrics.
