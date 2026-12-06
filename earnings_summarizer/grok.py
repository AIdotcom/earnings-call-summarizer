"""Minimal client for the xAI Grok chat completions API (OpenAI-compatible)."""

from __future__ import annotations

import json
import os

import requests

API_URL = os.environ.get("XAI_API_URL", "https://api.x.ai/v1/chat/completions")
DEFAULT_MODEL = os.environ.get("GROK_MODEL", "grok-4")


class GrokError(RuntimeError):
    pass


def has_api_key() -> bool:
    return bool(os.environ.get("XAI_API_KEY"))


def chat(messages: list[dict], *, model: str | None = None, json_mode: bool = False,
         temperature: float = 0.3, timeout: int = 120) -> str:
    """Send a chat request to Grok and return the assistant's text."""
    key = os.environ.get("XAI_API_KEY")
    if not key:
        raise GrokError("XAI_API_KEY is not set. Get one at https://console.x.ai or use --demo.")
    payload: dict = {"model": model or DEFAULT_MODEL, "messages": messages, "temperature": temperature}
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    resp = requests.post(API_URL, headers={"Authorization": f"Bearer {key}"}, json=payload, timeout=timeout)
    if resp.status_code != 200:
        raise GrokError(f"Grok API error {resp.status_code}: {resp.text[:300]}")
    return resp.json()["choices"][0]["message"]["content"]


def chat_json(messages: list[dict], **kwargs) -> dict:
    text = chat(messages, json_mode=True, **kwargs)
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:  # pragma: no cover - depends on the model
        raise GrokError(f"Grok did not return valid JSON: {text[:300]}") from exc
