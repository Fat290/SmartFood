"""Web Push (VAPID) delivery of reminders. Without VAPID keys in the environment, push is off and reminders stay
in-app only."""

import asyncio
import json
import logging
import uuid

import requests
from pywebpush import WebPushException, webpush
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.modules.notification.infrastructure.models import PushSubscription

log = logging.getLogger(__name__)

MAX_DEVICES = 10  # per user: the newest stay; each reminder goes to every one of them, one at a time


def enabled() -> bool:
    return bool(settings.vapid_public_key and settings.vapid_private_key)


class SqlPushSubscriptions:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def save(self, user_id: uuid.UUID, endpoint: str, p256dh: str, auth: str) -> None:
        """Insert or move an endpoint to this user (a browser re-subscribes after someone else signs in on it)."""
        await self.session.execute(delete(PushSubscription).where(PushSubscription.endpoint == endpoint))
        self.session.add(PushSubscription(user_id=user_id, endpoint=endpoint, p256dh=p256dh, auth=auth))
        await self.session.flush()
        newest = select(PushSubscription.id).where(PushSubscription.user_id == user_id).order_by(PushSubscription.created_at.desc(), PushSubscription.id)
        keep = (await self.session.scalars(newest.limit(MAX_DEVICES))).all()
        await self.session.execute(delete(PushSubscription).where(PushSubscription.user_id == user_id, PushSubscription.id.not_in(keep)))
        await self.session.commit()

    async def remove(self, user_id: uuid.UUID, endpoint: str) -> None:
        await self.session.execute(delete(PushSubscription).where(PushSubscription.user_id == user_id, PushSubscription.endpoint == endpoint))
        await self.session.commit()

    async def count(self, user_id: uuid.UUID) -> int:
        return len((await self.session.scalars(select(PushSubscription.id).where(PushSubscription.user_id == user_id))).all())


class WebPushSender:
    """Sends one reminder to every device of a user. A gone endpoint (404 / 410) is deleted, and so is one made with
    another VAPID key (403: the keys were replaced 2026-12-01; the browser makes a new one, PushToggle); other
    failures, a network error included, are logged and skipped: the reminder is stored in-app already, and one
    unreachable endpoint must not stop the reminders of everyone after it."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def __call__(self, user_id: uuid.UUID, message: dict[str, str]) -> None:
        """`message`: the text per language. The server does not know each device's language, so both go and the service
        worker shows the one its app is set to (public/sw.js)."""
        if not enabled():
            return
        subs = (await self.session.scalars(select(PushSubscription).where(PushSubscription.user_id == user_id))).all()
        payload = json.dumps({"title": "Smart Food Guardian", "body": message["en"], "texts": message, "url": "/"})
        for s in subs:
            info = {"endpoint": s.endpoint, "keys": {"p256dh": s.p256dh, "auth": s.auth}}
            try:
                await asyncio.to_thread(
                    webpush,
                    subscription_info=info,
                    data=payload,
                    vapid_private_key=settings.vapid_private_key,
                    vapid_claims={"sub": settings.vapid_subject},
                    ttl=12 * 3600,
                    timeout=10,
                )
            except WebPushException as exc:
                status = exc.response.status_code if exc.response is not None else None
                if status in (403, 404, 410):
                    await self.session.delete(s)
                else:
                    log.warning("Web push to %s failed: %s", s.endpoint[:60], exc)
            except requests.RequestException as exc:  # DNS, timeout, refused: not wrapped in WebPushException
                log.warning("Web push to %s failed: %s", s.endpoint[:60], exc)
        await self.session.commit()
