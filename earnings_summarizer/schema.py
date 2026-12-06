"""The output schema and a light validator, so Grok output is always predictable."""

from __future__ import annotations

SCHEMA = {
    "company": "string",
    "period": "string",
    "headline": "one-sentence summary of the quarter",
    "tone": {"score": "number from -1 (very negative) to 1 (very positive)", "label": "positive | neutral | negative",
             "rationale": "one sentence"},
    "key_metrics": [{"name": "string", "value": "string", "change": "string or null"}],
    "guidance": {"direction": "raised | maintained | lowered | initiated | none", "details": ["string"]},
    "highlights": ["string"],
    "risks": ["string"],
    "analyst_concerns": ["string"],
    "quotes": [{"speaker": "string", "quote": "verbatim, max 30 words"}],
}

TONE_LABELS = {"positive", "neutral", "negative"}
GUIDANCE_DIRECTIONS = {"raised", "maintained", "lowered", "initiated", "none"}


def normalize(data: dict) -> dict:
    """Fill missing keys, clamp values and coerce enums so renderers never break."""
    out = {
        "company": str(data.get("company") or "Unknown"),
        "period": str(data.get("period") or "Unknown"),
        "headline": str(data.get("headline") or ""),
    }
    tone = data.get("tone") or {}
    try:
        score = max(-1.0, min(1.0, float(tone.get("score", 0))))
    except (TypeError, ValueError):
        score = 0.0
    label = str(tone.get("label", "")).lower()
    if label not in TONE_LABELS:
        label = "positive" if score > 0.15 else "negative" if score < -0.15 else "neutral"
    out["tone"] = {"score": round(score, 2), "label": label, "rationale": str(tone.get("rationale", ""))}

    out["key_metrics"] = [
        {"name": str(m.get("name", "")), "value": str(m.get("value", "")), "change": m.get("change")}
        for m in data.get("key_metrics") or [] if isinstance(m, dict)
    ]
    g = data.get("guidance") or {}
    direction = str(g.get("direction", "none")).lower()
    out["guidance"] = {"direction": direction if direction in GUIDANCE_DIRECTIONS else "none",
                       "details": [str(x) for x in g.get("details") or []]}
    for key in ("highlights", "risks", "analyst_concerns"):
        out[key] = [str(x) for x in data.get(key) or []]
    out["quotes"] = [{"speaker": str(q.get("speaker", "")), "quote": str(q.get("quote", ""))}
                     for q in data.get("quotes") or [] if isinstance(q, dict)]
    return out
