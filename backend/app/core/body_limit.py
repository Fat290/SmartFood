"""Request body size limit, applied while the body streams in: a declared Content-Length over the limit is refused
before a byte is read, and a body without one (chunked) is counted chunk by chunk and cut off at the limit. So an
oversized upload never sits in memory or in Starlette's temp file in full."""

import json
import re

from starlette.types import ASGIApp, Message, Receive, Scope, Send

from app.core.config import settings
from app.core.exceptions import PayloadTooLarge
from app.core.messages_vi import translate

DEFAULT_MAX = 1024 * 1024  # JSON bodies: the largest real one (a scan confirmation) is a few KB
MULTIPART_SLACK = 64 * 1024  # boundaries and part headers around the photo
# Every route that takes a photo; tests/test_limits.py fails when a new one is missing here
PHOTO_ROUTES = re.compile(r"/api/v1/(users/me/avatar|vision/scans|vision/freshness|meals/analyze|meals/[^/]+/photo|cook/ideas/[^/]+/photo)")


def max_body(method: str, path: str) -> int:
    if method == "POST" and PHOTO_ROUTES.fullmatch(path):
        return settings.scan_max_bytes + MULTIPART_SLACK
    return DEFAULT_MAX


async def _refuse(scope: Scope, send: Send, limit: int) -> None:
    language = dict(scope["headers"]).get(b"accept-language", b"").decode("latin-1")
    detail = translate(f"The request body is larger than {limit // 1024} KB", language)
    body = json.dumps({"detail": detail, "code": "payload_too_large"}).encode()
    await send({"type": "http.response.start", "status": 413, "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
    await send({"type": "http.response.body", "body": body})


class BodyLimitMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        limit = max_body(scope["method"], scope["path"])
        declared = dict(scope["headers"]).get(b"content-length")
        if declared is not None and (not declared.isdigit() or int(declared) > limit):
            await _refuse(scope, send, limit)
            return
        seen = 0

        async def counted() -> Message:
            nonlocal seen
            message = await receive()
            if message["type"] == "http.request":
                seen += len(message.get("body", b""))
                if seen > limit:
                    raise PayloadTooLarge(f"The request body is larger than {limit // 1024} KB")
            return message

        await self.app(scope, counted, send)
