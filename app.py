"""Web UI: streamlit run app.py"""

from __future__ import annotations

import json
from pathlib import Path

import streamlit as st

from earnings_summarizer import grok
from earnings_summarizer.core import summarize, to_markdown

SAMPLE = (Path(__file__).parent / "examples" / "sample_transcript.txt").read_text(encoding="utf-8")

st.set_page_config(page_title="Earnings Call Summarizer", page_icon="🎙️", layout="wide")
st.title("🎙️ Earnings Call Summarizer")
st.caption("Paste a raw earnings-call transcript → tone, key metrics, guidance, risks and analyst concerns "
           "as a one-pager and as JSON.")

live = grok.has_api_key()
mode = "Grok" if live else "offline heuristic extractor (no XAI_API_KEY set)"
st.info(f"Engine: **{mode}**. The prefilled transcript is a fictional company, so you can try it right away.")

left, right = st.columns([2, 3])
with left:
    upload = st.file_uploader("…or upload a .txt transcript", type="txt")
    text = st.text_area("Transcript", upload.read().decode("utf-8", "ignore") if upload else SAMPLE, height=480)
    go = st.button("Summarize", type="primary", use_container_width=True)

with right:
    if go or "result" not in st.session_state:
        if len(text.strip()) < 200:
            st.warning("Paste a longer transcript (at least a few paragraphs).")
            st.stop()
        with st.spinner("Reading the call…"):
            try:
                st.session_state.result = summarize(text, demo=not live)
            except grok.GrokError as exc:
                st.error(str(exc))
                st.stop()
    r = st.session_state.result
    t1, t2 = st.tabs(["One-pager", "JSON"])
    with t1:
        md = to_markdown(r)
        st.markdown(md)
        st.download_button("Download .md", md, file_name="earnings_summary.md")
    with t2:
        st.json(r)
        st.download_button("Download .json", json.dumps(r, indent=2), file_name="earnings_summary.json")

st.caption("Open source: github.com/AIdotcom/earnings-call-summarizer · Not investment advice.")
