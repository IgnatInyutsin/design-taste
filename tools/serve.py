#!/usr/bin/env python3
"""Serve the design-taste tournament locally from the repository root.

Usage:
    python3 tools/serve.py --name "Игнат"
    python3 tools/serve.py --port 8765 --no-browser
"""
from __future__ import annotations

import argparse
import http.server
import threading
import urllib.parse
import webbrowser
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        # Keep the terminal readable; errors still show.
        if args and str(args[1] if len(args) > 1 else "").startswith(("4", "5")):
            super().log_message(fmt, *args)


def main():
    parser = argparse.ArgumentParser(description="Run a local design-taste tournament server.")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--bind", default="127.0.0.1")
    parser.add_argument("--name", default="", help="Optional participant name to prefill the tournament URL.")
    parser.add_argument("--no-browser", action="store_true", help="Do not open a browser window.")
    args = parser.parse_args()

    handler = partial(Handler, directory=str(ROOT))
    try:
        httpd = http.server.ThreadingHTTPServer((args.bind, args.port), handler)
    except OSError as exc:
        print(f"Could not bind {args.bind}:{args.port}: {exc}")
        print("Try another port: python3 tools/serve.py --port 8766")
        raise SystemExit(1)

    base = f"http://{args.bind}:{args.port}"
    url = f"{base}/site/"
    if args.name.strip():
        url += "?name=" + urllib.parse.quote(args.name.strip(), safe="")

    print("design-taste tournament is running")
    print(f"  Site:         {url}")
    print(f"  Project:      {base}/")
    print(f"  Research:     {base}/research/design-styles.md")
    print(f"  Skills out:   {ROOT / 'dist'}/<skill-name>/  (when built)")
    print("Press Ctrl+C to stop.")
    if not args.no_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server.")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
