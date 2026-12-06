# earnings-call-summarizer 🎙️

**Paste in a raw earnings-call transcript and get structured JSON or a one-page Markdown summary back.**

It uses the [xAI Grok API](https://docs.x.ai) in JSON mode with a fixed schema, so the output is predictable enough to feed into spreadsheets, screeners or dashboards:

- **Tone**: management tone from −1 to +1, with a label and a short rationale
- **Key metrics**: revenue, margins, free cash flow and backlog, each with its change
- **Guidance**: raised, maintained, lowered or initiated, with the details
- **Highlights**, **risks** and **what analysts pushed on**
- **Verbatim quotes**

**▶ Live demo: [huggingface.co/spaces/BetaZeta/earnings-call-summarizer](https://huggingface.co/spaces/BetaZeta/earnings-call-summarizer)**. The browser version (`web/index.html`) runs the offline extractor client-side and gives the same output as `--demo`.

## Example

Input: [`examples/sample_transcript.txt`](examples/sample_transcript.txt), the call of a fictional company.
Output: [`examples/sample_summary_demo.md`](examples/sample_summary_demo.md).

```
| Tone            | Guidance  |
|-----------------|-----------|
| 🟡 neutral +0.08 | ⬆️ raised |

| Metric       | Value        | Change                    |
| Revenue      | $412 million | grew 24%                  |
| Gross Margin | 47.5%        | expanded 260 basis points |
...
```

## Quick start

```bash
pip install -r requirements.txt

# Offline demo: heuristic extractor, no key needed
python -m earnings_summarizer examples/sample_transcript.txt --demo

# Live with Grok
export XAI_API_KEY=xai-...
python -m earnings_summarizer my_transcript.txt --json --out summary.json
cat transcript.txt | python -m earnings_summarizer -      # stdin works too

streamlit run app.py                                      # web UI (uses Grok when XAI_API_KEY is set)
```

The web UI needs `pip install streamlit`.

## How it works

1. `core.py` sends the transcript to Grok with a strict JSON schema (`schema.py`) at a low temperature.
2. `schema.normalize()` checks and repairs the response. It fills in missing keys, clamps the tone to [−1, 1] and coerces the labels to known values, so a slightly malformed response never breaks the Markdown output.
3. `offline.py` is a keyword and regex baseline. It powers `--demo` and gives a reference point to compare Grok's output against.

## Tests

```bash
pytest -q
```

## Roadmap

- [ ] Quarter-over-quarter diff: what changed versus the last call
- [ ] Batch mode over a folder of transcripts, exported to CSV
- [ ] Hedging-language detector ("we believe", "too early to say")

---

MIT licensed. **Not investment advice.** The sample transcript is fictional.
