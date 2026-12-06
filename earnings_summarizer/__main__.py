"""CLI: python -m earnings_summarizer transcript.txt [--demo] [--json] [--out FILE]"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import grok
from .core import summarize, to_markdown


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="earnings-call-summarizer")
    p.add_argument("transcript", help="Path to a .txt transcript, or '-' for stdin")
    p.add_argument("--demo", action="store_true", help="Offline heuristic extractor (no API key)")
    p.add_argument("--json", action="store_true", help="Output JSON instead of Markdown")
    p.add_argument("--model", help="Grok model (default: $GROK_MODEL or grok-4)")
    p.add_argument("--out", help="Write output to this file")
    a = p.parse_args(argv)

    text = sys.stdin.read() if a.transcript == "-" else Path(a.transcript).read_text(encoding="utf-8")
    demo = a.demo or not grok.has_api_key()
    if demo and not a.demo:
        print("XAI_API_KEY not set → running in demo mode.\n", file=sys.stderr)

    result = summarize(text, demo=demo, model=a.model)
    out = json.dumps(result, indent=2, ensure_ascii=False) if a.json else to_markdown(result)
    if a.out:
        Path(a.out).write_text(out, encoding="utf-8")
        print(f"Saved → {a.out}")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
