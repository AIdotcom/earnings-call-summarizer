"""Summarize a transcript with Grok (live) or heuristics (demo), and render Markdown."""

from __future__ import annotations

import json

from . import grok, offline
from .schema import SCHEMA, normalize

SYSTEM = (
    "You are an equity research analyst. Read the earnings call transcript and return ONLY a JSON object "
    "matching this schema:\n" + json.dumps(SCHEMA, indent=2) +
    "\nRules: use only facts stated in the transcript; quotes must be verbatim; keep each list item under 30 words; "
    "tone.score reflects management's tone, not your opinion of the stock."
)
MAX_CHARS = 120_000  # keep long transcripts within a safe context budget


def summarize(transcript: str, *, demo: bool = False, model: str | None = None) -> dict:
    if demo:
        return normalize(offline.extract(transcript))
    raw = grok.chat_json(
        [{"role": "system", "content": SYSTEM}, {"role": "user", "content": transcript[:MAX_CHARS]}],
        model=model, temperature=0.1,
    )
    return normalize(raw)


def _bullets(items: list[str]) -> str:
    return "\n".join(f"- {x}" for x in items) or "- _None mentioned_"


def to_markdown(r: dict) -> str:
    emoji = {"positive": "🟢", "neutral": "🟡", "negative": "🔴"}[r["tone"]["label"]]
    arrow = {"raised": "⬆️", "lowered": "⬇️", "maintained": "➡️", "initiated": "🆕", "none": "—"}[r["guidance"]["direction"]]
    metrics = "\n".join(f"| {m['name']} | {m['value']} | {m['change'] or ''} |" for m in r["key_metrics"])
    quotes = "\n".join(f"> “{q['quote']}” — *{q['speaker']}*\n" for q in r["quotes"])
    return f"""# {r['company']} · {r['period']} earnings call

**{r['headline']}**

| Tone | Guidance |
|---|---|
| {emoji} {r['tone']['label']} ({r['tone']['score']:+.2f}) | {arrow} {r['guidance']['direction']} |

## Key metrics
| Metric | Value | Change |
|---|---|---|
{metrics or '| – | – | – |'}

## Guidance
{_bullets(r['guidance']['details'])}

## Highlights
{_bullets(r['highlights'])}

## Risks
{_bullets(r['risks'])}

## What analysts pushed on
{_bullets(r['analyst_concerns'])}

## Quotes
{quotes or '_None_'}
"""
