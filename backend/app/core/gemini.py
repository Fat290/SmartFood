"""One way to build the Gemini client. The SDK's own retry is turned off: on a 429 (the free tier allows only a few
requests a day for some models) it backs off silently for minutes and the request hangs. Failing fast lets the
caller say "limit reached" instead."""

import asyncio
import base64
import logging

from google import genai
from google.genai import types
from pydantic import BaseModel

from app.core.config import settings

log = logging.getLogger(__name__)

# Seconds to wait before each new try when Gemini answers 5xx ("high demand" is common on the free tier). A 429
# (quota used up) is never retried: it would only spend more of the quota. The caller's own timeout still bounds it all
RETRY_DELAYS = (2.0, 5.0)


def client() -> genai.Client:
    return genai.Client(
        api_key=settings.gemini_api_key,
        http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(attempts=1),
            timeout=int(settings.gemini_timeout_seconds * 1000),  # milliseconds
        ),
    )


def is_overloaded(exc: BaseException) -> bool:
    """5xx from the model (503 "high demand" on the free tier is common): temporary, worth a "try again" message."""
    status = getattr(exc, "status_code", None) or getattr(exc, "code", None)
    return isinstance(status, int) and 500 <= status <= 504


def is_rate_limited(exc: BaseException) -> bool:
    """429 from either API surface of the SDK (models raise ClientError.code, interactions a RateLimitError)."""
    return 429 in (getattr(exc, "code", None), getattr(exc, "status_code", None)) or "RateLimit" in type(exc).__name__


async def ask_json[T: BaseModel](client: genai.Client, model: str, prompt: str, image: bytes, mime_type: str, schema: type[T]) -> T:
    """One photo + prompt in, the reply parsed into `schema` (strict JSON). Retries only an overloaded model."""
    data = base64.b64encode(image).decode("ascii")
    for attempt, delay in enumerate((*RETRY_DELAYS, None), start=1):
        try:
            interaction = await client.aio.interactions.create(
                model=model,
                input=[{"type": "text", "text": prompt}, {"type": "image", "data": data, "mime_type": mime_type}],
                response_format={"type": "text", "mime_type": "application/json", "schema": schema.model_json_schema()},
            )
            break
        except Exception as exc:
            if delay is None or not is_overloaded(exc):
                raise
            log.warning("Gemini overloaded (try %d), retrying in %.0f s", attempt, delay)
            await asyncio.sleep(delay)
    text = getattr(interaction, "output_text", None)  # a stream has none; we never ask for one
    if not isinstance(text, str) or not text:
        raise ValueError("Gemini returned no JSON")
    return schema.model_validate_json(text)
