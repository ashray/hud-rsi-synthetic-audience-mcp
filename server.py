"""MCP server for synthetic audience feedback on draft assets."""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from typing import Any

import httpx
from fastmcp import FastMCP

mcp = FastMCP("synthetic-audience")

DEFAULT_TUNED_MODEL = "accounts/ashraymalhotra1-m6wa/models/odysim-verifier-gemma4-rft-20260621"


@dataclass
class Feedback:
    provider: str
    model: str
    resonance_score: float
    confidence: str
    verdict: str
    likely_reactions: list[str]
    objections: list[str]
    edit_suggestions: list[str]
    best_next_test: str


def _clamp_score(value: Any) -> float:
    try:
        score = float(value)
    except (TypeError, ValueError):
        return 0.5
    return max(0.0, min(1.0, score))


def _extract_json(text: str) -> dict[str, Any] | None:
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError:
        return None


def _feedback_prompt(asset_text: str, audience_profile: str, asset_type: str, goal: str) -> list[dict[str, str]]:
    system = """You are a synthetic audience verifier.
Predict whether a draft asset will resonate with a target audience.
Be specific about the audience's likely reaction, not generic writing advice.
Return only JSON with keys: resonance_score, confidence, verdict, likely_reactions, objections, edit_suggestions, best_next_test."""
    user = f"""Asset type: {asset_type}
Audience profile: {audience_profile}
Goal: {goal or "not specified"}

Draft asset:
{asset_text}

Score resonance from 0.0 to 1.0. Use concise strings and lists."""
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def _provider_choice(requested: str) -> tuple[str, str] | None:
    requested_provider = (requested or "auto").lower()
    env_provider = (os.getenv("SYNTH_AUDIENCE_PROVIDER") or "").lower()
    provider = env_provider if requested_provider == "auto" and env_provider else requested_provider
    model = os.getenv("SYNTH_AUDIENCE_MODEL") or ""
    tuned_model = os.getenv("SYNTH_AUDIENCE_TUNED_MODEL") or model
    if provider in {"tuned", "rft", "fireworks-tuned", "fireworks_tuned"}:
        return "fireworks", tuned_model or DEFAULT_TUNED_MODEL
    if provider == "auto":
        if os.getenv("OPENAI_API_KEY"):
            return "openai", model or "gpt-4o-mini"
        if os.getenv("ANTHROPIC_API_KEY"):
            return "anthropic", model or "claude-3-5-haiku-latest"
        if os.getenv("FIREWORKS_API_KEY"):
            return "fireworks", model or "accounts/fireworks/models/llama-v3p1-8b-instruct"
        return None
    return provider, model or {
        "openai": "gpt-4o-mini",
        "anthropic": "claude-3-5-haiku-latest",
        "fireworks": "accounts/fireworks/models/llama-v3p1-8b-instruct",
    }.get(provider, "")


def _openai_chat(messages: list[dict[str, str]], model: str) -> str:
    api_key = os.environ["OPENAI_API_KEY"]
    with httpx.Client(timeout=45) as client:
        response = client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={"model": model, "messages": messages, "temperature": 0.2, "response_format": {"type": "json_object"}},
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]


def _fireworks_chat(messages: list[dict[str, str]], model: str) -> str:
    api_key = os.environ["FIREWORKS_API_KEY"]
    with httpx.Client(timeout=45) as client:
        response = client.post(
            "https://api.fireworks.ai/inference/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={"model": model, "messages": messages, "temperature": 0.2, "max_tokens": 700},
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]


def _anthropic_chat(messages: list[dict[str, str]], model: str) -> str:
    api_key = os.environ["ANTHROPIC_API_KEY"]
    system = messages[0]["content"]
    user = messages[1]["content"]
    with httpx.Client(timeout=45) as client:
        response = client.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": model,
                "system": system,
                "messages": [{"role": "user", "content": user}],
                "temperature": 0.2,
                "max_tokens": 700,
            },
        )
        response.raise_for_status()
        blocks = response.json().get("content", [])
        return "".join(block.get("text", "") for block in blocks if block.get("type") == "text")


def _normalize_feedback(raw: dict[str, Any], provider: str, model: str) -> Feedback:
    return Feedback(
        provider=provider,
        model=model,
        resonance_score=_clamp_score(raw.get("resonance_score")),
        confidence=str(raw.get("confidence") or "medium"),
        verdict=str(raw.get("verdict") or "No verdict returned."),
        likely_reactions=[str(x) for x in raw.get("likely_reactions", [])][:5],
        objections=[str(x) for x in raw.get("objections", [])][:5],
        edit_suggestions=[str(x) for x in raw.get("edit_suggestions", [])][:5],
        best_next_test=str(raw.get("best_next_test") or "Run a small target-reader readout."),
    )


def _run_feedback(asset_text: str, audience_profile: str, asset_type: str, goal: str, backend: str) -> Feedback | str:
    provider_choice = _provider_choice(backend)
    if provider_choice is None:
        return "No model provider is configured. Set OPENAI_API_KEY, ANTHROPIC_API_KEY, or FIREWORKS_API_KEY."
    provider, model = provider_choice
    if provider not in {"openai", "anthropic", "fireworks"}:
        return f"Unsupported backend `{provider}`. Use `auto`, `openai`, `anthropic`, `fireworks`, or `tuned`."

    messages = _feedback_prompt(asset_text, audience_profile, asset_type, goal)
    try:
        if provider == "openai":
            text = _openai_chat(messages, model)
        elif provider == "anthropic":
            text = _anthropic_chat(messages, model)
        else:
            text = _fireworks_chat(messages, model)
        data = _extract_json(text)
        if not data:
            raise ValueError("provider did not return JSON")
        return _normalize_feedback(data, provider, model)
    except Exception as exc:
        return f"`{provider}` request failed for model `{model}`: {type(exc).__name__}: {exc}"


def _format_feedback(feedback: Feedback) -> str:
    lines = [
        f"Provider: `{feedback.provider}`",
        f"Model: `{feedback.model}`",
        f"Predicted resonance: `{feedback.resonance_score:.2f}`",
        f"Confidence: `{feedback.confidence}`",
        "",
        f"Verdict: {feedback.verdict}",
        "",
        "Likely audience reactions:",
        *[f"- {item}" for item in feedback.likely_reactions],
        "",
        "Likely objections:",
        *[f"- {item}" for item in feedback.objections],
        "",
        "Suggested edits:",
        *[f"- {item}" for item in feedback.edit_suggestions],
        "",
        f"Best next test: {feedback.best_next_test}",
    ]
    return "\n".join(lines)


@mcp.tool
def synthetic_audience_feedback(
    asset_text: str,
    audience_profile: str,
    asset_type: str = "blog_post",
    goal: str = "",
    backend: str = "auto",
) -> str:
    """Predict whether a draft asset will resonate with a target audience."""
    if not asset_text.strip():
        return "Missing `asset_text`: paste the blog post, landing copy, email, pitch, or announcement to evaluate."
    if not audience_profile.strip():
        return "Missing `audience_profile`: describe the audience whose likely reaction should be predicted."
    feedback = _run_feedback(asset_text, audience_profile, asset_type, goal, backend)
    if isinstance(feedback, str):
        return feedback
    return _format_feedback(feedback)


if __name__ == "__main__":
    transport = os.getenv("MCP_TRANSPORT", "stdio")
    if transport in {"http", "sse", "streamable-http"}:
        mcp.run(
            transport=transport,
            host=os.getenv("MCP_HOST", "0.0.0.0"),
            port=int(os.getenv("PORT", os.getenv("MCP_PORT", "8000"))),
            path=os.getenv("MCP_PATH", "/mcp"),
            stateless_http=os.getenv("MCP_STATELESS_HTTP", "true").lower() == "true",
        )
    else:
        mcp.run()
