from urllib.parse import urlparse

from fastapi import APIRouter, Response, status
from pydantic import BaseModel, Field, field_validator

from app.core.config import settings
from app.core.deps import CurrentUserId, SessionDep
from app.modules.notification.infrastructure import push

router = APIRouter(prefix="/notifications", tags=["notifications"])

# The server POSTs to the endpoint a browser sends, so only real push services are accepted (no SSRF to internal hosts)
PUSH_HOSTS = ("fcm.googleapis.com", "push.services.mozilla.com", "notify.windows.com", "push.apple.com")


class PushStatusRead(BaseModel):
    public_key: str | None = Field(..., description="VAPID application server key; null when push is off on the server")
    devices: int = Field(..., description="Browsers or phones of this user that receive reminders")


class PushKeys(BaseModel):
    p256dh: str = Field(..., min_length=20, max_length=120)
    auth: str = Field(..., min_length=8, max_length=40)


class PushSubscribe(BaseModel):
    endpoint: str = Field(..., max_length=1000, description="PushSubscription.endpoint from the browser")
    keys: PushKeys = Field(..., description="PushSubscription keys")

    @field_validator("endpoint")
    @classmethod
    def _known_push_service(cls, v: str) -> str:
        u = urlparse(v)
        host = u.hostname or ""
        if u.scheme != "https" or not any(host == h or host.endswith("." + h) for h in PUSH_HOSTS):
            raise ValueError("Not a known push service endpoint")
        return v


class PushUnsubscribe(BaseModel):
    endpoint: str = Field(..., max_length=1000)


@router.get("/push", response_model=PushStatusRead)
async def push_status(session: SessionDep, user_id: CurrentUserId) -> PushStatusRead:
    """Whether the server can push (its public key) and how many devices of the caller are subscribed."""
    return PushStatusRead(
        public_key=settings.vapid_public_key if push.enabled() else None, devices=await push.SqlPushSubscriptions(session).count(user_id)
    )


@router.post("/push/subscriptions", status_code=status.HTTP_204_NO_CONTENT)
async def subscribe(body: PushSubscribe, session: SessionDep, user_id: CurrentUserId) -> Response:
    """UC4: this browser receives the caller's reminders as push notifications."""
    await push.SqlPushSubscriptions(session).save(user_id, body.endpoint, body.keys.p256dh, body.keys.auth)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/push/unsubscribe", status_code=status.HTTP_204_NO_CONTENT)
async def unsubscribe(body: PushUnsubscribe, session: SessionDep, user_id: CurrentUserId) -> Response:
    await push.SqlPushSubscriptions(session).remove(user_id, body.endpoint)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
