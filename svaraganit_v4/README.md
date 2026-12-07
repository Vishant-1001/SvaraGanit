# SvaraGanit v5.0 (`स्वरगणित`) — Executable Application & Benchmark Suite

**Track:** GHCI 27 Hackathon — Problem Statement 2: *Accessible Learning*

SvaraGanit is an offline-capable, screen-reader-first Progressive Web Application and neuro-symbolic engine enabling blind and low-vision learners in India to explore and solve multi-step algebra, multi-header Data Interpretation tables, and DC circuit/triangle geometry problems in **Hindi (`hi`), Tamil (`ta`), and Indian English (`en`)** — transitioning seamlessly from answer-blind `SymPy` Guided Practice to a zero-AI, mode-salted SHA-256 `Certified Offline Exam Slate`.

## Quickstart (`3` Commands)

```powershell
# 1. Run full 18-test automated verification suite (v4 backward-compat + v5 full-stack/security/ARIA/SQLite)
.\.venv\Scripts\pytest.exe -vv --durations=10

# 2. Run reproducible 24-item trilingual SvaraBench-v5 & 5-way ablation evaluation
.\.venv\Scripts\python.exe -m svaraganit.benchmark_runner

# 3. Launch live Screen-Reader-First Web PWA & FastAPI server on http://127.0.0.1:8000
.\.venv\Scripts\python.exe -m svaraganit
```

## Optional Live GenAI Configuration (Zero Unapproved Spend)
By default, `GenAIGateway` operates with `allow_live_api=False` (`₹0.00` spend, deterministic offline fallback transparently tagged `provenance="offline_fallback"`). To enable live `Gemini 2.5 Flash` JSON scene/intent proposals during online sessions, set `GEMINI_API_KEY` in your environment and initialize `GenAIGateway(allow_live_api=True)`. Note: **`Exam Slate Mode` hard-blocks all GenAI calls (`ExamModeLockError` / `HTTP 403`) regardless of API key presence.**
