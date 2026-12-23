"""Start the web app: `python -m svaraganit [--host H] [--port P]`."""

from __future__ import annotations

import argparse
import os

import uvicorn


def main() -> None:
    ap = argparse.ArgumentParser(prog="svaraganit")
    ap.add_argument("--host", default=os.environ.get("SVARA_HOST", "127.0.0.1"), help="address to listen on (default: this computer only)")
    ap.add_argument("--port", type=int, default=int(os.environ.get("SVARA_PORT", "8000")))
    a = ap.parse_args()
    uvicorn.run("svaraganit.api:app", host=a.host, port=a.port, server_header=False)


if __name__ == "__main__":
    main()
