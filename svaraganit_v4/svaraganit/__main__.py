"""CLI entry point (`python -m svaraganit`) starting the SvaraGanit v5.0 Offline-First PWA & API Server."""

from __future__ import annotations

import uvicorn


def main() -> None:
    uvicorn.run("svaraganit.api:app", host="127.0.0.1", port=8000, reload=False)


if __name__ == "__main__":
    main()
