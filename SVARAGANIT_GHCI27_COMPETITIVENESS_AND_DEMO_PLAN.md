> **Historical document (v4.0). Do not use it for the submission.** Its scores, test counts, demo steps and "certified" wording do not describe the current app. Use the [competition strategy](GHCI27_SVARAGANIT_COMPETITION_STRATEGY.md), [demo script](GHCI27_SVARAGANIT_DEMO_SCRIPT.md), [judge Q&A](GHCI27_SVARAGANIT_JUDGE_QA.md) and [submission checklist](GHCI27_SVARAGANIT_SUBMISSION_CHECKLIST.md) instead. The original text follows unchanged.

# SVARAGANIT v4.0 — PHASE FIFTEEN: GHCI 27 COMPETITIVENESS AUDIT & LIVE DEMO PLAN

> **Deliverable:** `SVARAGANIT_GHCI27_COMPETITIVENESS_AND_DEMO_PLAN.md`  
> **Official Source Check:** Re-verified against [MyCareernet Problem Statements](https://mycareernet.co/events/ghci-27-hackathon-problem-statements/) (`SV01`) and [GHCI 27 Contest Portal](https://mycareernet.co/mycareernet/contests/AnitaB-org-India-GHCI-27-Hackathon-Human-Cen-324) (`SV02`)  
> **Reference Implementation:** [`svaraganit_v4/`](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/svaraganit_v4) (`10/10` test suites passing)

---

## 1. Official GHCI 27 Track 2 Compliance Audit

| Official Track 2 Requirement (`SV01`, `SV02`) | How `SvaraGanit v4.0` Satisfies It | Verification Status |
|---|---|---|
| **1. GenAI as an essential core component** | `Gemini 2.5 Flash` drives Set-of-Mark relational graph & prose-given extraction (`Path A` & `Path C`), and constrained multilingual LLM intent parsing + answer-redacted Socratic hint verbalization power `Guided Practice Mode`. | Verified (`Architecture V4`) |
| **2. Name ONE specific learner group & ONE real barrier** | **Blind and low-vision secondary (`Grades 8–10`) & RPwD exam learners** facing the **absence of an accessible non-visual STEM derivation & diagram-reasoning workspace without a human scribe**. | Verified (`User Research`) |
| **3. Test on real course material in >=1 Indian language besides English** | Tested on **NCERT Class 9–10 Hindi (*Ganit* & *Vigyan*)**, **Tamil Nadu SCERT Tamil (*Kanitham* & *Ariviyal*)**, and bilingual **IBPS/SSC/CUET Data Interpretation** items. | Core Hindi & Tamil verbalizer/intent tests executed (`Phase 14`); full 90-item `SvaraBench` scheduled Days 12–14 |
| **4. Measurable before-and-after on comprehension or access** | Quantifies (a) False-Tier-1 diagram swap rate (`v3.0` broken `SAT` $\to$ `0.0%`), (b) Syllables/step (`42+` $\to$ `<=16`), (c) Independent scribe-free completion (`<20%` raw PDF $\to$ `>=80%` target), and (d) Unassisted post-test transfer. | Metrics & separation enforced in `Validation Plan V4` |
| **5. Round 1 & Round 2 Deliverables** | Round 1 (`Dec 11–13`): `<=500` words plain text; Round 2 (`Jan 3, 2027`): PPT + `3–5 min` MP4 (`<=100 MB`) + clean GitHub repository. | Ready |

---

## 2. Brutally Honest Internal Scorecard Evaluation

*Official numeric weights per judging pillar are unpublished on `SV01`/`SV02` (**I cannot confirm this**). Below we apply the explicitly labelled 9-criterion internal framework from Section 18 — scoring **`SvaraGanit v4.0` as it actually stands today (core Python engine + tests implemented; frontend PWA & human pilot pending)** vs. **projected post-17-day sprint readiness**, with zero score inflation:*

| Criterion | Weight | Current Today Score (`/10`) | Post-17-Day Sprint Target (`/10`) | Honest Evidence & Justification |
|---|---:|---:|---:|---|
| **1. Severity & Relevance of Learner Problem** | 15% | **9.2** | **9.2** | Grounded in `63.6%`/`95.5%` NCERT/SCERT failure (`SV04`), post-Grade 7 STEM dropout (`SV05`), and 2025–2026 Supreme Court screen-reader exam mandates (`SV09`). |
| **2. Defensible Novelty & Competitive Differentiation** | 15% | **8.4** | **8.6** | Lowered honestly from inflated claims after discovering `MathVoice` (`SV13`) & `Access8Math` (`SV16`), then strengthened genuinely via **3-Way Betti Concordance**, **Indic `स्वर-पाठ`**, **`SymPy` answer-scrubbed fading**, and **DEPwD Locked Exam Slate**. |
| **3. Technical Depth & GenAI Contribution** | 15% | **8.8** | **9.0** | Principled neuro-symbolic split (`SINA` + `BiNSGPS` + `S2L` + `MisconceptDialogue` insights) where GenAI proposes structured graphs/intents and deterministic math/Betti invariants enforce safety. |
| **4. Measurable Educational / Accessibility Impact** | 15% | **6.8** *(Today)* | **8.7** *(Post-Pilot)* | **Uninflated Today Score:** Automated core unit/latency/syllable/leakage tests pass today, *but* the 90-item `SvaraBench` & $N=8\text{–}10$ adult BLV crossover study have not yet been run! |
| **5. Human-Centred Design & Ethical Rigor** | 10% | **9.1** | **9.3** | Zero diagnostic profiling, zero `TalkBack` double-speaking (`SV29`), non-voice 4-Tile parity, anti-ceiling learner override, and `TIER_2` disclosed ambiguity. |
| **6. Demonstrated Functionality & Reliability** | 15% | **6.5** *(Today)* | **8.8** *(Post-Sprint)* | **Uninflated Today Score:** Core `svaraganit_v4` Python engine & FastAPI contracts pass `10/10` test suites (`0.017 ms` p95 AST diff, `410 B` gzip pack), *but* Next.js PWA, `OpenCV` CCL wrapper, and live STT/VLM wiring remain to be built in the 17-day sprint. |
| **7. Hackathon Feasibility (17-Day Window)** | 5% | **9.0** | **9.2** | Removing Ray Optics, DIY Nemeth, and 5-language sprawl makes the remaining PWA + `OpenCV`/VLM glue highly achievable for 3–4 engineers in 17 days. |
| **8. Commercial Sustainability** | 5% | **8.3** | **8.5** | Pivoting away from `Codemantra` (`SV30`) to Indian RPwD Test-Prep SDKs + University Enabling Units yields realistic `62%–64%` margins (including `TIER_2` human QA!) and `5.1-month` payback. |
| **9. Presentation & Live Demo Strength** | 5% | **8.5** | **9.2** | `Screen-Curtain` blackout + live `Practice -> Locked Exam Slate` switch + honest `TIER_2` ambiguity recovery is viscerally memorable and verifiable on stage. |
| **Weighted Total** | **100%** | **`80.65 / 100` *(Today Actual)*** | **`89.15 / 100` *(Jan 3 Deliverable)*** | Separates current tested core from completed Round 2 submission with complete transparency. |

---

## 3. Authentic 4-Minute Live Demonstration Plan (Zero Mocked Inference)

**Strict Integrity Rule:** Every live vs. pre-compiled step is labelled transparently on screen; zero pre-recorded chat responses are disguised as live AI.

1. **`0:00–0:35` | Real Baseline Failure (`B1` & `B3` on Actual NCERT Class 10 Hindi PDF):**
   - Show an actual **NCERT Class 10 Hindi *Vigyan* Ch. 11 Electricity page** ($R_1 = 4\,\Omega$ in series with $R_2 = 6\,\Omega \parallel R_3 = 12\,\Omega$, $V = 12\,\text{V}$).
   - Android `TalkBack` announces `"Unlabeled Graphic"` and mangles fractions; raw VLM chat (`B3`) dumps 130 words and **blurts out the final answer (`1.5 A`)**, destroying learning and violating exam rules (`SV08`).
2. **`0:35–1:15` | Live 3-Way Neuro-Symbolic Compilation:**
   - Upload the PDF page live to `POST /api/v4/packs/compile`. Display the inspector panel showing **`Path A` Prose Givens (`V=12, R1=4, R2=6, R3=12`)**, **`Path B` Masked Wire CCL (`Betti B1 = 2` — parallel loop confirmed!)**, and **`Path C` `Gemini 2.5 Flash` Graph** agreeing $\to$ **`TIER_1_VERIFIED` (`<2 KB` `.svara` problem pack)**.
3. **`1:15–2:25` | Eyes-Free `Guided Practice Mode` (`Screen Curtain ON`, `speechSynthesis` Muted):**
   - Enable `TalkBack` + `Screen Curtain` (mirrored on judge monitor):
     - Swipe across native disclosure buttons — hear **zero double-speaking**, crisp Hindi `स्वर-पाठ` chunking (`[भिन्न खंड]`), and `35 ms` node earcons.
     - **Live Deliberate Misconception (Voice):** Tap `Speak Step` (`200 ms` silence gate + `880 Hz` pip) and say in Hindi: *"R_p बराबर अठारह"* ($6 + 12 = 18$).
     - System shows `<1s` Read-Back, catches `PARALLEL_SERIES_CONFUSION` deterministically via `SymPy`, and speaks the **Answer-Redacted Hindi Socratic Hint** (`0` mention of `4 Ω` or `1.5 A`!).
     - **Noisy-Room Fallback Proof:** Unplug/mute the mic and complete the next step (`1/R_p = 3/12` $\to$ `[Invert Both Sides]` $\to$ `R_p = 4`) using the **4-Tile Eyes-Free Action Bar**, hearing the **9-syllable LCA Step-Diff** (`"दायाँ पक्ष बदलकर बना: 4"`).
4. **`2:25–3:20` | Airplane-Mode Switch into `Certified Offline Exam Slate Mode` (`XRCVC/CBSE` Compliant):**
   - Toggle **Wi-Fi/Data OFF** and switch to **`Certified Exam Slate Mode`**.
   - Attempt to tap `Hint` $\to$ show live **`ExamModeLockError (HTTP 403 / Client Lock)`** blocking AI assistance! Enter final exam steps solo, then tap **Export** to show the **Sighted-Invigilator Print HTML/PDF (with valid SHA-256 Audit Chain)** alongside **Unicode Bharati + `MathCAT` Nemeth Braille**!
5. **`3:20–4:00` | Adversarial Honesty Test (`Series-vs-Parallel Discordance & Blurry Scan`):**
   - Feed a low-contrast/partially occluded scan where `Pixel B1` disagrees with `VLM B1`: watch `SvaraGanit v4` **refuse to fake `TIER_1_VERIFIED`**, announce **`TIER_2_DISCLOSED_AMBIGUITY`**, and show the 10-second Sighted-Teacher Confirm Card vs. Solo Learner Tagged Assumption!
   - *Explicit Disclosure of Any Simulated Element:* Only the institutional multi-tenant billing table in the admin settings tab is static UI (`[B2B Billing Preview]`); 100% of compilation, concordance, AST diffing, `SymPy` checking, Exam Lock, and Braille/HTML export run live!
