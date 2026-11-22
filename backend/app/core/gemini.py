"""One way to build the Gemini client. The SDK's own retry is turned off: on a 429 (the free tier allows only a few
requests a day for some models) it backs off silently for minutes and the request hangs. Failing fast lets the
caller say "limit reached" instead."""

from google import genai
from google.genai import types

from app.core.config import settings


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
