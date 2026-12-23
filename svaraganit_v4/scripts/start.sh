#!/bin/sh
# Creates the virtual environment on first use, then starts the app on this computer only.
set -e
cd "$(dirname "$0")/.."
[ -x .venv/bin/python ] || { python3.12 -m venv .venv && .venv/bin/python -m pip install -r requirements.txt; }
echo "Open http://localhost:${1:-8000}  (Ctrl+C stops the server)"
exec .venv/bin/python -m svaraganit --port "${1:-8000}"
