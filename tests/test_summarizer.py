from pathlib import Path

from earnings_summarizer.core import summarize, to_markdown
from earnings_summarizer.offline import tone_score
from earnings_summarizer.schema import normalize

SAMPLE = (Path(__file__).parent.parent / "examples" / "sample_transcript.txt").read_text()


def test_normalize_fills_and_clamps():
    r = normalize({"tone": {"score": 7, "label": "ecstatic"}, "guidance": {"direction": "UP"}})
    assert r["tone"] == {"score": 1.0, "label": "positive", "rationale": ""}
    assert r["guidance"]["direction"] == "none"
    assert r["risks"] == [] and r["company"] == "Unknown"


def test_tone_score_signs():
    assert tone_score("record strong growth") > 0
    assert tone_score("headwind pressure uncertainty") < 0
    assert tone_score("the cat sat") == 0


def test_demo_extraction_on_sample():
    r = summarize(SAMPLE, demo=True)
    assert r["company"] == "Northwind Robotics"
    assert r["period"] == "Q3 2026"
    assert r["guidance"]["direction"] == "raised"
    names = {m["name"] for m in r["key_metrics"]}
    assert {"Revenue", "Gross Margin", "Free Cash Flow"} <= names
    revenue = next(m for m in r["key_metrics"] if m["name"] == "Revenue")
    assert revenue["value"] == "$412 million" and revenue["change"] == "grew 24%"
    assert any("tariff" in x.lower() for x in r["risks"])
    assert len(r["analyst_concerns"]) == 2


def test_markdown_renders():
    md = to_markdown(summarize(SAMPLE, demo=True))
    assert md.startswith("# Northwind Robotics · Q3 2026")
    for h in ("## Key metrics", "## Guidance", "## Risks", "## Quotes"):
        assert h in md
