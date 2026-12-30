"""Fixed-window request counters kept in process memory: they protect the Gemini free-tier quota (one user must not
spend everyone's scans) and slow down password and invite-code guessing.
shortcut: per process and reset by a restart; fine for the one-process deploy, move the counts to Postgres or Redis
if the API ever runs as several workers."""

import json
import re
import time

from starlette.types import ASGIApp, Receive, Scope, Send

from app.core.config import settings
from app.core.exceptions import TooManyRequests
from app.core.messages_vi import translate

_MAX_KEYS = 10_000


class Limit:
    def __init__(self, max_hits: int, window_seconds: float, message: str) -> None:
        self.max_hits = max_hits
        self.window = window_seconds
        self.message = message
        self._hits: dict[str, tuple[float, int]] = {}  # key -> (window start, hits in it)

    def _window(self, key: str, now: float) -> tuple[float, int]:
        start, n = self._hits.get(key, (now, 0))
        return (now, 0) if now - start >= self.window else (start, n)

    def check(self, key: str, cost: int = 1) -> None:
        """Raise 429 when `cost` more requests for `key` would not fit in its window; counts nothing."""
        if self._window(key, time.monotonic())[1] + cost > self.max_hits:
            raise TooManyRequests(self.message)

    def hit(self, key: str, cost: int = 1) -> None:
        """Count `cost` requests for `key`, or raise 429 when they would not fit in its window."""
        now = time.monotonic()
        start, n = self._window(key, now)
        if n + cost > self.max_hits:
            raise TooManyRequests(self.message)
        self._hits[key] = (start, n + cost)
        if len(self._hits) > _MAX_KEYS:  # forget finished windows, so the dict cannot grow without bound
            self._hits = {k: v for k, v in self._hits.items() if now - v[0] < self.window}


def check_all(*uses: tuple[Limit, str, int]) -> None:
    """Raise 429 when any of these (limit, key, cost) is full; counts nothing. Before work that costs before it counts."""
    for limit, key, cost in uses:
        limit.check(key, cost)


def spend(*uses: tuple[Limit, str, int]) -> None:
    """Count one request against several limits (limit, key, cost), or against none when any is full: a 429 from the
    server-wide limit does not use up the user's own. No await in between, so no other request runs in the middle."""
    check_all(*uses)
    for limit, key, cost in uses:
        limit.hit(key, cost)


# Every Gemini request of the whole server per 24 h, whatever feature makes it: the per-feature limits alone add up to
# more than the free tier's 500 a day. A chat message counts CHAT_CALLS: up to 3 tool rounds and the answer
# (advisory/infrastructure/assistant_ai.py MAX_ROUNDS); most take 2, the summary of older turns sometimes one more
AI_CALLS = Limit(settings.ai_server_daily_limit, 24 * 3600, "The app has used today's AI requests for everyone; try again tomorrow")
CHAT_CALLS = 4


# Per client IP and minute, on top of the per-user daily quotas above (uvicorn takes the IP from X-Forwarded-For
# only when the proxy's address is in FORWARDED_ALLOW_IPS)
_AUTH_PATHS = {"/api/v1/auth/login", "/api/v1/auth/register", "/api/v1/auth/google"}
# Counted apart from signing in: whoever gets here has usually just spent those tries on a wrong password
_RESET_PATHS = {"/api/v1/auth/forgot-password", "/api/v1/auth/reset-password"}
# The model calls (Gemini): a photo analysis, a dish photo, the cook picks, the shopping ideas, an assistant reply
_HEAVY = re.compile(r"^/api/v1/(vision/scans|meals/analyze|cook/picks|shopping/ideas|assistant/conversations/[^/]+/messages)$")


def bucket(method: str, path: str) -> str | None:
    """Which per-minute limit a request counts against; None: not limited (health probe, CORS preflight)."""
    if method == "OPTIONS" or not path.startswith("/api/v1/") or path == "/api/v1/health":
        return None
    if method == "POST" and path in _AUTH_PATHS:
        return "auth"
    if method == "POST" and path in _RESET_PATHS:
        return "reset"
    if method == "POST" and _HEAVY.match(path):
        return "heavy"
    return "default"


class RateLimitMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app
        self.limits = {
            "auth": Limit(settings.rate_limit_auth_per_minute, 60, "Too many sign-in attempts from this network; wait a minute"),
            "reset": Limit(settings.rate_limit_auth_per_minute, 60, "Too many password resets from this network; wait a minute"),
            "heavy": Limit(settings.rate_limit_heavy_per_minute, 60, "Too many AI requests from this network; wait a minute"),
            "default": Limit(settings.rate_limit_default_per_minute, 60, "Too many requests from this network; wait a minute"),
        }

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        name = bucket(scope["method"], scope["path"]) if scope["type"] == "http" else None
        if name is None:
            await self.app(scope, receive, send)
            return
        client = scope.get("client")
        try:
            self.limits[name].hit(client[0] if client else "unknown")
        except TooManyRequests as exc:
            language = dict(scope["headers"]).get(b"accept-language", b"").decode("latin-1")
            body = json.dumps({"detail": translate(exc.message, language), "code": exc.code}).encode()
            headers = [(b"content-type", b"application/json"), (b"retry-after", b"60"), (b"content-length", str(len(body)).encode())]
            await send({"type": "http.response.start", "status": 429, "headers": headers})
            await send({"type": "http.response.body", "body": body})
            return
        await self.app(scope, receive, send)
