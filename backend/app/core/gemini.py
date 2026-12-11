"""One way to build the Gemini client. The SDK's own retry is turned off: on a 429 (the free tier allows only a few
requests a day for some models) it backs off silently for minutes and the request hangs. Failing fast lets the
caller say "limit reached" instead."""

import asyncio
import io
import logging

from google import genai
from google.genai import types
from PIL import Image
from pydantic import BaseModel

from app.core.config import settings

log = logging.getLogger(__name__)

# Seconds to wait before each new try when Gemini answers 5xx ("high demand" is common on the free tier). A 429
# (quota used up) is never retried: it would only spend more of the quota. The caller's own timeout still bounds it all
RETRY_DELAYS = (2.0, 5.0)
# Gemini counts a photo as the same number of tokens at 1920 and at 768 px, so a large one only costs upload time
# (measured 2026-12-11: 637 KB 4-16 s to the first token, 160 KB 1.4-2.1 s, the same foods named)
PHOTO_SIDE = 1024


def client() -> genai.Client:
    return genai.Client(
        api_key=settings.gemini_api_key,
        http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(attempts=1),
            timeout=int(settings.gemini_timeout_seconds * 1000),  # milliseconds
        ),
    )


def _chain(exc: BaseException) -> list[BaseException]:
    """The error and what caused it: LangChain wraps the SDK's error (2026-12-01, the assistant runs on LangChain)."""
    out: list[BaseException] = []
    seen: BaseException | None = exc
    while seen is not None and seen not in out and len(out) < 5:
        out.append(seen)
        seen = seen.__cause__ or seen.__context__
    return out


def is_overloaded(exc: BaseException) -> bool:
    """5xx from the model (503 "high demand" on the free tier is common): temporary, worth a "try again" message."""
    for e in _chain(exc):
        status = getattr(e, "status_code", None) or getattr(e, "code", None)
        if isinstance(status, int) and 500 <= status <= 504:
            return True
    return False


def is_rate_limited(exc: BaseException) -> bool:
    """429 from either API surface of the SDK (models raise ClientError.code, interactions a RateLimitError)."""
    return any(429 in (getattr(e, "code", None), getattr(e, "status_code", None)) or "RateLimit" in type(e).__name__ for e in _chain(exc))


def shrink(photo: bytes) -> bytes:
    """The photo as a JPEG of at most PHOTO_SIDE px. CPU-bound: call it in a thread."""
    with Image.open(io.BytesIO(photo)) as img:
        small = img.convert("RGB")
    small.thumbnail((PHOTO_SIDE, PHOTO_SIDE))
    out = io.BytesIO()
    small.save(out, format="JPEG", quality=80)
    return out.getvalue()


async def ask_json[T: BaseModel](
    client: genai.Client, model: str, prompt: str, image: bytes | None, schema: type[T]
) -> T:
    """A prompt (and a photo, if given) in, the reply parsed into `schema` (strict JSON). Retries only an overloaded model."""
    parts = [types.Part.from_text(text=prompt)]
    if image is not None:  # before the text: after it, Gemini agreed with wrong detector labels (checked 2026-12-11)
        parts.insert(0, types.Part.from_bytes(data=await asyncio.to_thread(shrink, image), mime_type="image/jpeg"))
    for attempt, delay in enumerate((*RETRY_DELAYS, None), start=1):
        try:
            # Not the Interactions API: the same request took 3-6 s there and 1.4-1.7 s here (measured 2026-12-11)
            reply = await client.aio.models.generate_content(
                model=model,
                contents=types.UserContent(parts),
                config=types.GenerateContentConfig(
                    response_mime_type="application/json", response_json_schema=schema.model_json_schema()
                ),
            )
            break
        except Exception as exc:
            if delay is None or not is_overloaded(exc):
                raise
            log.warning("Gemini overloaded (try %d), retrying in %.0f s", attempt, delay)
            await asyncio.sleep(delay)
    if not reply.text:  # blocked or cut off
        raise ValueError("Gemini returned no JSON")
    return schema.model_validate_json(reply.text)
