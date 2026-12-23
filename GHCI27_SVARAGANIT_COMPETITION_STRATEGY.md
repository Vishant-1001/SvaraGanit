# GHCI 27: SvaraGanit competition strategy

Updated 23 December 2026 for v5.0. Rules checked the same day on the [official contest page](https://mycareernet.co/mycareernet/contests/AnitaB-org-India-GHCI-27-Hackathon-Human-Cen-324). Dates and tasks are in the [submission checklist](GHCI27_SVARAGANIT_SUBMISSION_CHECKLIST.md).

## The pitch

> "For a blind student, an accessible PDF makes a maths question readable. It does not give them anywhere to work it out. SvaraGanit is that place: line-by-line working in Hindi, Tamil and English, by ear, that keeps going without the internet."

**Learner group:** blind and low-vision students in Classes 9 and 10, and entrance-exam candidates.
**Barrier:** no practical way to do multi-step maths without sight or a scribe.

## Against the six criteria

The page names six criteria and gives no weights.

| Criterion | What we can show | What is weak |
|---|---|---|
| Problem understanding | One group and one barrier. A 2021 Vidhi Centre audit found 63.6% of sampled NCERT chapters not fully accessible | We have not spoken with learners about this version |
| Innovation | Working, mistake diagnosis, tables, circuits and offline use around one shared maths structure | Similar single features exist elsewhere. Claim the combination, not each part |
| Effective use of GenAI | Clear limits: AI proposes, fixed rules check, results are labelled | **Never run with live Gemini. This is the largest risk under the rules** |
| Technical feasibility | Working app, 245 tests, full journey with the server stopped | Not tested on an Android phone. Figures tested on clean drawings only |
| Human-centred design | Keyboard, touch and voice routes; three colour themes; private by default | **No screen-reader or learner testing** |
| Impact and scalability | Runs on the learner's device with no AI cost for practice | No evidence of better learning, no customers, no public hosting |

The challenge brief, as recorded on 7 December, also asks for testing on real course material in an Indian language and a measurable before-and-after. We have original Hindi and Tamil problems and software measurements only.

## Best use of the time before 1 January

1. Run live Gemini and record what works and what fails.
2. Try the app with NVDA and TalkBack, and fix what breaks.
3. Watch even two or three blind learners use it, with consent, and compare it with how they work now.
4. Add a small set of real Hindi and Tamil textbook problems that you have the right to use.
5. Record the video, then finish the slides.

If time runs short, do the first two.

## Round 1 text

This is the text prepared on 7 December, unchanged. This repository does not show whether it was submitted. If it was, judges may compare it with Round 2, so be ready to correct these points:

| Round 1 said | True of this version |
|---|---|
| Tested on Hindi NCERT, Tamil SCERT and IBPS items | Tested on original problems written at that level |
| Cuts syllables per step by more than 50% | Average falls from 12.2 to 9.7, about 20%. All 34 worked steps are within 16 |
| 0% false acceptance of figures and 0% answer leakage | None found in 8 figure and table items and 8 hint probes that we wrote |
| Operates offline on low-cost Android phones | Works offline in Edge on Windows. Android not tested |
| Figures checked by loop count (Betti number) | Replaced. The whole labelled graph is now compared, because loop counts let wrong circuits through |
| Zero screen-reader double-speaking | Built to avoid it. Not confirmed with a real screen reader |
| Read-back in under one second, and ready for noisy classrooms | Not measured with real speech |
| Scribe-free exam slate | A practice slate with no official approval |

```text
PROBLEM & TARGET LEARNER
Across India, blind and low-vision (BLV) secondary students (Grades 8-10) and RPwD competitive-exam aspirants (CUET, IBPS, SSC) face a severe "doing mathematics" barrier. Audits show 63.6% of NCERT and 95.5% of State SCERT PDFs fail screen readers, while MathCAT (built into NVDA) still speaks zero Indian languages (no Hindi or Tamil). Worse, even when static documents are remediated, learners have no non-visual workspace to work out multi-step equations, resistor circuits, or Data Interpretation (DI) tables: physical Taylor Frames overwrite intermediate steps, sighted teachers cannot read Nemeth Braille, and conversational AI chatbots overwhelm auditory working memory, leak final answers, hallucinate diagram topology, and are banned in exam halls.

SOLUTION: SVARAGANIT
SvaraGanit is an offline-capable, screen-reader-first Progressive Web App and neuro-symbolic engine that lets BLV learners independently explore and solve multi-step algebra, multi-header DI tables, and DC circuit/triangle problems in Hindi, Tamil, and Indian English—transitioning seamlessly from Guided Practice to a Zero-AI Scribe-Free Exam Slate.

CORE GENAI & NEURO-SYMBOLIC ARCHITECTURE
SvaraGanit assigns GenAI strictly where probabilistic understanding is essential, and deterministic algorithms where mathematical truth is non-negotiable:
1. 3-Way Verified Problem Compilation: Constrained multimodal GenAI proposes prose givens and diagram node-edge graphs, which are cross-checked deterministically against a 2D Raster Connected-Component Betti Cycle-Rank (B1) analyzer and table-grid validator. Concordant items achieve TIER_1_VERIFIED; mismatches trigger TIER_2_DISCLOSED_AMBIGUITY (with a 10-second sighted-teacher confirmation card) or TIER_3_ABSTAINED—eliminating silent series-vs-parallel hallucinations.
2. Single-Focus Indic Structure-Chunk Navigation: Equations compile into a shared Canonical SvaraAST folded into navigable auditory chunks with clause-punctuated Hindi, Tamil, and English verbalization (Svara-Path), parallel W3C MathML, header-pinned 2D DI table navigation, and zero screen-reader double-speaking.
3. Echo-Safe Dual Step Authoring: Learners author steps via a 200ms silence-gated vernacular speech pipeline (resolving code-mixed Hindi/Tamil commands into symbol-table-constrained ASTIntent JSON with a <1s Read-Back confirmation gate) OR a 100% non-voice 4-Tile Structural Action Bar for noisy classrooms.
4. Given-Aware SymPy Tutoring vs. Locked Offline Exam Slate: In Guided Practice, SymPy verifies step equivalence (including given substitutions), diagnoses specific algebraic/circuit/DI misconceptions, and generates Socratic hints passed through a trilingual and rational-equivalence zero-answer-leakage scrubber. Switching to Exam Slate Mode hard-locks all AI and hints offline, recording a mode-salted SHA-256 step ledger and exporting both Sighted-Teacher Print HTML and NIEPVD 2025 Bharati + Nemeth Braille.

MEASURABLE IMPACT & SUSTAINABLE SCALE
Tested on Hindi NCERT, Tamil SCERT, and IBPS DI items, SvaraGanit cuts per-step auditory syllable load by >50% (<=16 syllables via Lowest-Common-Ancestor AST diffs), achieves 0% false-Tier-1 diagram topology swaps and 0% answer leakage, and operates offline on low-cost Android phones at Rs 0 forever for learners—funded sustainably via B2B institutional SDK and campus Enablement Unit licenses (Rs 14,999-24,999/month).
```
