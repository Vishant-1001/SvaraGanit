# SvaraGanit v5.0: deployment guide

## On one computer

From `svaraganit_v4`, with Python 3.12 installed:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start.ps1
```

Open <http://localhost:8000>, then check the server:

```powershell
Invoke-RestMethod http://localhost:8000/healthz
```

The reply should show `status: ok` and `version: 5.0.0`.

## Settings

All are optional environment variables. `.env.example` lists them, but the app does not read `.env` files itself.

| Variable | Default | Purpose |
|---|---|---|
| `SVARA_HOST` | `127.0.0.1` | Address to listen on |
| `SVARA_PORT` | `8000` | Port |
| `SVARA_DB_PATH` | `svaraganit_sessions.sqlite3` | Database file |
| `GEMINI_API_KEY` | none | Turns AI help on. Google may charge for use |
| `SVARA_GENAI_MODEL` | `gemini-3.5-flash` | Check [Google's list](https://ai.google.dev/gemini-api/docs/deprecations) before relying on a model |
| `SVARA_GENAI_ENABLED` | `1` | `0` keeps AI off even with a key |

## For a classroom or the public

This has not been done or tested. Before opening it to others:

1. Put it behind a web server that provides **HTTPS**. Without it, phones cannot use the app offline or use the microphone.
2. Add request limits and access control at that web server. The app has no login.
3. Keep the app on `127.0.0.1` and let only the web server reach it.
4. Run a single app process. Its write lock and AI request limit work within one process.
5. Decide how long to keep learner data, and get consent suited to the learners' ages.
6. Finish the screen-reader checks in the [accessibility report](SVARAGANIT_ACCESSIBILITY_TEST_REPORT.md).

## Back up and upgrade

1. Stop the server.
2. Copy the database file, together with any `-wal` and `-shm` files beside it.
3. Install the new version and start it. The database upgrades itself.

A database from v5.0 upgrades in place. The old version may not open an upgraded one, so keep the copy.

Learners see "An update is ready" and choose when to switch.

## Problems

| Symptom | What to do |
|---|---|
| Port already in use | `powershell -File scripts\start.ps1 -Port 8010` |
| App does not open offline | Open it once online first, using `localhost` or HTTPS |
| AI help is not offered | Check that `/healthz` does not say `not_configured`, then restart after setting the key |
| No Hindi or Tamil voice | Install the voice in the device settings, or use a screen reader |
