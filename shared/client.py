"""Shared Google Gen AI client factory, timing metrics, and log helpers."""

from __future__ import annotations

import json
import os
import random
import sys
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()

NEON_MODEL: str = os.getenv("GEMINI_NEON_MODEL", "gemini-4-neon")
HYDROGEN_MODEL: str = os.getenv("GEMINI_HYDROGEN_MODEL", "gemini-4-hydrogen")
CALL_INTERVAL_SEC: float = float(os.getenv("GEMINI_CALL_INTERVAL_SEC", "6.0"))
DEFAULT_MAX_RETRIES: int = int(os.getenv("GEMINI_MAX_RETRIES", "10"))
RETRY_BASE_SEC: float = float(os.getenv("GEMINI_RETRY_BASE_SEC", "2.0"))
RETRY_MAX_SEC: float = float(os.getenv("GEMINI_RETRY_MAX_SEC", "60.0"))
RETRYABLE_STATUS_CODES: tuple[int, ...] = (429, 500, 502, 503, 504)

_last_call_ts: float = 0.0


@dataclass
class RunMetrics:
    """Captured latency, token usage, and retry count for a single model call."""

    step: str
    model: str
    thinking_level: str | None
    latency_sec: float
    prompt_tokens: int | None
    candidates_tokens: int | None
    thoughts_tokens: int | None
    total_tokens: int | None
    retries: int = 0


def _compute_backoff_sec(attempt: int, exc: errors.APIError) -> float:
    """Calculate truncated exponential backoff with equal jitter (respecting Retry-After)."""
    response = getattr(exc, "response", None)
    headers = getattr(response, "headers", None) or {}
    retry_after = headers.get("retry-after") or headers.get("Retry-After")
    if retry_after:
        try:
            return min(RETRY_MAX_SEC, max(1.0, float(retry_after)))
        except ValueError:
            pass

    cap = min(RETRY_MAX_SEC, RETRY_BASE_SEC * (2**attempt))
    return random.uniform(cap * 0.5, cap)


def get_client() -> genai.Client:
    """Initialize a Google Gen AI client from environment variables.

    Supports both Vertex AI (GOOGLE_GENAI_USE_VERTEXAI=true with ADC)
    and Gemini Developer API (GEMINI_API_KEY).
    """
    use_vertex = os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "true").lower() == "true"
    if use_vertex:
        project = os.getenv("GOOGLE_CLOUD_PROJECT")
        location = os.getenv("GOOGLE_CLOUD_LOCATION", "global")
        return genai.Client(vertexai=True, project=project, location=location)

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "Set GOOGLE_GENAI_USE_VERTEXAI=true (with ADC) or provide GEMINI_API_KEY."
        )
    return genai.Client(api_key=api_key)


def timed_generate(
    client: genai.Client,
    *,
    step: str,
    model: str,
    contents: Any,
    thinking_level: str | None = None,
    system_instruction: str | None = None,
    tools: list[Any] | None = None,
    disable_afc: bool = False,
    response_mime_type: str | None = None,
    response_schema: Any | None = None,
    max_retries: int | None = None,
) -> tuple[types.GenerateContentResponse, RunMetrics]:
    """Call generate_content while recording wall-clock latency and token usage.

    Enforces an optional cooldown between API calls (GEMINI_CALL_INTERVAL_SEC) and
    retries transient 429/5xx responses with truncated exponential backoff + jitter.
    Cooldown and retry wait times are excluded from the recorded model latency.
    """
    global _last_call_ts
    retries_limit = DEFAULT_MAX_RETRIES if max_retries is None else max_retries

    config_kwargs: dict[str, Any] = {}
    if thinking_level:
        config_kwargs["thinking_config"] = types.ThinkingConfig(
            thinking_level=thinking_level
        )
    if system_instruction:
        config_kwargs["system_instruction"] = system_instruction
    if tools:
        config_kwargs["tools"] = tools
    if disable_afc:
        config_kwargs["automatic_function_calling"] = (
            types.AutomaticFunctionCallingConfig(disable=True)
        )
    if response_mime_type:
        config_kwargs["response_mime_type"] = response_mime_type
    if response_schema:
        config_kwargs["response_schema"] = response_schema

    config = types.GenerateContentConfig(**config_kwargs) if config_kwargs else None

    # Pace consecutive requests to reduce 429 bursts on Vertex AI global endpoint.
    if CALL_INTERVAL_SEC > 0 and _last_call_ts > 0:
        since_last = time.perf_counter() - _last_call_ts
        if since_last < CALL_INTERVAL_SEC:
            wait = CALL_INTERVAL_SEC - since_last
            print(
                f"[cooldown] waiting {wait:.1f}s before calling {model} ({step})...",
                file=sys.stderr,
                flush=True,
            )
            time.sleep(wait)

    response: types.GenerateContentResponse | None = None
    elapsed = 0.0
    retries_used = 0
    for attempt in range(retries_limit + 1):
        start = time.perf_counter()
        try:
            response = client.models.generate_content(
                model=model,
                contents=contents,
                config=config,
            )
            elapsed = round(time.perf_counter() - start, 3)
            _last_call_ts = time.perf_counter()
            break
        except errors.APIError as exc:
            is_retryable = getattr(exc, "code", None) in RETRYABLE_STATUS_CODES
            if not is_retryable or attempt == retries_limit:
                raise
            retries_used += 1
            backoff = _compute_backoff_sec(attempt, exc)
            print(
                f"[retry {attempt + 1}/{retries_limit}] {model} returned {exc.code}; "
                f"exponential backoff {backoff:.1f}s...",
                file=sys.stderr,
                flush=True,
            )
            time.sleep(backoff)

    assert response is not None

    usage = getattr(response, "usage_metadata", None)
    metrics = RunMetrics(
        step=step,
        model=model,
        thinking_level=thinking_level,
        latency_sec=elapsed,
        prompt_tokens=getattr(usage, "prompt_token_count", None) if usage else None,
        candidates_tokens=getattr(usage, "candidates_token_count", None) if usage else None,
        thoughts_tokens=getattr(usage, "thoughts_token_count", None) if usage else None,
        total_tokens=getattr(usage, "total_token_count", None) if usage else None,
        retries=retries_used,
    )
    return response, metrics


def save_run_log(log_dir: Path, prefix: str, payload: dict[str, Any]) -> Path:
    """Persist structured execution logs as JSON for blog write-ups and comparisons."""
    log_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out_path = log_dir / f"{prefix}_{ts}.json"
    serialized = {
        "timestamp_utc": ts,
        **payload,
    }
    out_path.write_text(
        json.dumps(serialized, ensure_ascii=False, indent=2, default=asdict),
        encoding="utf-8",
    )
    return out_path
