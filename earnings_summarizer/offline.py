"""Offline extractor: keyword and regex heuristics. Used in --demo mode and as a sanity baseline."""

from __future__ import annotations

import re

POSITIVE = {"record", "strong", "growth", "grew", "expanded", "raising", "raised", "confident", "ahead",
            "improving", "excited", "beat", "exceeded", "stable", "momentum", "win"}
NEGATIVE = {"headwind", "headwinds", "tight", "delayed", "decline", "uncertainty", "pressure", "slowdown",
            "cautious", "weak", "lowered", "risk", "tariffs", "slipped", "losing", "miss"}
RISK_WORDS = ("headwind", "uncertain", "tariff", "tight", "delay", "pressure", "risk", "slowdown", "cautious")
GUIDE_WORDS = ("guidance", "we expect", "outlook", "full-year", "full year")
METRIC_NAMES = re.compile(r"\b(revenue|gross margin|operating margin|free cash flow|backlog|eps)\b", re.I)
DOLLAR_RE = re.compile(r"\$[\d.,]+ ?(?:million|billion)?")
PCT_RE = re.compile(r"(?<!up )(?<!grew )(?<!down )\b[\d.]+%")
DOLLAR_METRICS = {"revenue", "free cash flow", "backlog", "eps"}


def _sentences(text: str) -> list[tuple[str, str]]:
    """Split into (speaker, sentence) pairs."""
    out = []
    for line in text.splitlines():
        speaker, _, body = line.partition(":")
        if not body:
            continue
        for sent in re.split(r"(?<=[.!?])\s+", body.strip()):
            if sent:
                out.append((speaker.strip(), sent.strip()))
    return out


def tone_score(text: str) -> float:
    words = re.findall(r"[a-z]+", text.lower())
    pos = sum(w in POSITIVE for w in words)
    neg = sum(w in NEGATIVE for w in words)
    return 0.0 if pos + neg == 0 else (pos - neg) / (pos + neg)


def extract(text: str) -> dict:
    lines = [l for l in text.splitlines() if l.strip()]
    title = lines[0] if lines else ""
    period = re.search(r"Q[1-4]\s*\d{4}", title)
    company = re.split(r"\s*[-(]", title)[0].strip() or "Unknown"
    sents = _sentences(text)
    mgmt = [(sp, s) for sp, s in sents if not sp.lower().startswith(("analyst", "operator"))]

    metrics, seen = [], set()
    for _, s in mgmt:
        if any(w in s.lower() for w in ("we expect", "raising", "outlook", "we anticipate")):
            continue  # forward-looking numbers belong in guidance, not reported metrics
        for m in METRIC_NAMES.finditer(s):
            name = m.group(1).lower()
            rest = s[m.end():]
            found = DOLLAR_RE.search(rest) if name in DOLLAR_METRICS else PCT_RE.search(rest)
            if name in seen or not found:
                continue
            seen.add(name)
            chg = re.search(r"(up|down|grew|expanded)[^.,]*?([\d.]+ ?(?:%|basis points))", s)
            metrics.append({"name": name.title(), "value": found.group(0).strip(),
                            "change": f"{chg.group(1)} {chg.group(2)}" if chg else None})

    guidance = [s for _, s in mgmt if any(w in s.lower() for w in GUIDE_WORDS)
                and re.search(r"\d", s) and "ahead of" not in s.lower() and "too early" not in s.lower()]
    gl = " ".join(guidance).lower()
    direction = ("raised" if "raising" in gl or "raised" in gl else "lowered" if "lower" in gl
                 else "maintained" if "reaffirm" in gl or "maintain" in gl else "initiated" if guidance else "none")
    risks = [s for _, s in mgmt if any(w in s.lower() for w in RISK_WORDS)]
    concerns = [body.strip() for sp, _, body in (l.partition(":") for l in text.splitlines())
                if sp.strip().lower().startswith("analyst") and body.strip()]
    score = tone_score(" ".join(s for _, s in mgmt))
    quotes = [{"speaker": sp, "quote": s} for sp, s in mgmt if len(s.split()) <= 30
              and any(w in s.lower() for w in ("record", "confident", "not losing", "excited"))][:3]
    highlights = [s for _, s in mgmt if any(w in s.lower() for w in ("record", "grew", "signed", "expanded", "repurchased"))]

    return {
        "company": company,
        "period": period.group(0) if period else "Unknown",
        "headline": highlights[0] if highlights else "",
        "tone": {"score": score, "rationale": "Keyword balance of positive vs negative language in management remarks."},
        "key_metrics": metrics,
        "guidance": {"direction": direction, "details": guidance},
        "highlights": highlights[:5],
        "risks": risks[:5],
        "analyst_concerns": concerns,
        "quotes": quotes,
    }
