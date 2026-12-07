# GHCI 27 — SVARAGANIT v5.0 (`स्वरगणित`) SUBMISSION & COMPLIANCE CHECKLIST

> **Deliverable:** `GHCI27_SVARAGANIT_SUBMISSION_CHECKLIST.md`  
> **Verified Against:** [MyCareernet Official GHCI 27 Contest Portal](https://mycareernet.co/mycareernet/contests/AnitaB-org-India-GHCI-27-Hackathon-Human-Cen-324) (Checked Dec 7, 2026)

---

## 1. Team & Registration Eligibility Gate (`Before Dec 10, 2026, 1:29 PM IST`)
- [ ] **Team Size `1–4` Verified:** All members registered via the official MyCareernet team formation link under **My Team**.
- [ ] **Mandatory Woman Participant Verified:** At least **one woman team member** has accepted her team invite under **My Team** (teams without at least one woman are automatically disqualified).
- [ ] **Single-Team & Single-Challenge Rule Verified:** Every member belongs to **only one team**, and the team is submitting **exclusively to Problem Statement 2: Accessible Learning**.
- [ ] **Team Lead Upload Access Verified:** Confirmed who holds the **Team Lead** account (only the Team Lead can upload Round 1 and Round 2 submissions).

---

## 2. Round 1 Idea Submission Gate (`Dec 11–13, 2026`)
- [x] **Plain-Text Portal Submission Prepared (`<= 500` Words):** Ready in [GHCI27_SVARAGANIT_COMPETITION_STRATEGY.md](file:///C:/Users/hehe/.gemini/antigravity/scratch/ghci27-accessible-learning/GHCI27_SVARAGANIT_COMPETITION_STRATEGY.md) (`462 words` exact).
- [ ] **No PDF Uploaded in Round 1:** Official rule explicitly rejects PDF uploads in Round 1 — paste plain text directly into the MyCareernet portal form.
- [x] **Track 2 Four-Point Litmus Check Included:**
  - [x] Specific learner group named (*Blind & low-vision Grades 8–10 and RPwD exam learners*).
  - [x] Real structural barrier named (*Absence of an eyes-free multi-step math/DI derivation & zero-AI exam workspace*).
  - [x] Real Indian-language courseware named (*NCERT Hindi, TN SCERT Tamil, IBPS/CUET DI*).
  - [x] Measurable before/after comprehension & access metrics included (*`74.84%` compound syllable reduction, `0%` false-Tier-1 diagram swaps, `0%` answer leakage*).

---

## 3. Round 2 Prototype Submission Gate (`Jan 1–3, 2027` Window)
- [x] **Working Source Code Repository (`svaraganit_v4/` upgraded to `v5.0`):**
  - [x] Full-stack `FastAPI + SymPy + NumPy + SQLite3 + Offline-First Semantic PWA` implemented.
  - [x] Zero hardcoded API keys, secrets, or learner PII in git history (`.gitignore` active).
  - [x] All `18/18` automated `pytest` tests passing (`test_execution_report_v5.log`).
  - [x] Reproducible 24-item trilingual benchmark & 5-way ablation artifact (`benchmark_results_v5.json`).
  - [x] Open-source & model licenses documented (`SymPy` BSD, `FastAPI` MIT, `NumPy` BSD, `Pydantic` MIT, `Gemini 2.5 Flash` opt-in API).
- [ ] **Presentation Deck (`PPT` / `.pptx`):**
  - [ ] Covers all 6 mandatory Round 2 topics: (1) Solution overview & key features, (2) Tech stack & system architecture, (3) GenAI models & bounded responsibilities, (4) Data sources & 3-way concordance processing, (5) Security, privacy (`DPDP 2023`) & responsible AI (`IS 17802` ACR), and (6) Scalability & sustainable B2B unit economics.
  - [ ] Explicitly labels `[INTERNALLY-TESTED]` metrics vs. `[ACTUAL-USER-STUDY]` status (zero fabricated claims).
- [ ] **Prototype Demonstration Video (`.mp4`):**
  - [ ] Duration strictly **`3–5 minutes`** (`4:15` scripted in `GHCI27_SVARAGANIT_DEMO_SCRIPT.md`).
  - [ ] File format **`.mp4`** and file size strictly **`<= 100 MB`**.
  - [ ] Clear voiceover + audible screen-reader / live-region captions demonstrating: NCERT Hindi circuit compilation, single-focus chunk exploration, given substitution, answer-blind `SymPy` misconception hint, non-voice 4-Tile step, IBPS DI table navigation, offline `Exam Slate` lock + HTML/Braille export, and `TIER_2` 10-second teacher ambiguity confirmation.
- [ ] **Repository Accessibility Check:** GitHub repository link set to **Public** (or accessible to judges without login friction) with 3-command quickstart `README.md` verified on a clean machine.
