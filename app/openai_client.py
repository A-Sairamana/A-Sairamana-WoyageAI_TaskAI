"""
Thin wrapper around the OpenAI SDK with timeouts and simple retries.

Rationale:
- Keep third-party details out of business logic (generator.py).
- Provide conservative defaults that behave deterministically for evaluation.
"""

import os
import asyncio
from typing import Any, Dict
from openai import AsyncOpenAI
from openai import APIError, RateLimitError, APITimeoutError


OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Fail fast if the key is absent at runtime; tests can monkeypatch/environ.
if not OPENAI_API_KEY:
    # We don't raise here to keep import-time side effects minimal in tests.
    # The first call will fail with a clear error if key is missing.
    pass

_client: AsyncOpenAI | None = None


def get_client() -> AsyncOpenAI:
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=OPENAI_API_KEY, timeout=20.0)  # seconds
    return _client


async def chat_json(system: str, user: str, temperature: float = 0.3, max_tokens: int = 350) -> Dict[str, Any]:
    """
    Calls OpenAI chat completion and returns the message content string.
    Implements light retry w/ exponential backoff for transient errors.
    """
    client = get_client()

    attempt = 0
    backoff = 0.8  # seconds
    last_exc: Exception | None = None

    while attempt < 3:
        try:
            resp = await client.chat.completions.create(
                model=OPENAI_MODEL,
                temperature=temperature,
                max_tokens=max_tokens,
                messages=[
                    {"role": "system", "content": system.strip()},
                    {"role": "user", "content": user.strip()},
                ],
            )
            content = resp.choices[0].message.content or ""
            return {"content": content.strip()}
        except (RateLimitError, APITimeoutError, APIError) as exc:
            last_exc = exc
            # Backoff on transient issues; deterministic total wait is short.
            await asyncio.sleep(backoff)
            backoff *= 2
            attempt += 1

    # After retries, surface a concise error upward.
    raise RuntimeError(f"OpenAI call failed after retries: {last_exc}")
