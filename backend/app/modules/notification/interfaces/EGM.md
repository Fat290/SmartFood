# Notification / Interfaces

## Overview
HTTP layer for Web Push. router.py lets a signed-in user read the push status, subscribe a browser and unsubscribe it. This router has no routes for listing or reading notifications.

Depends on: app.core.config (settings); app.core.deps (CurrentUserId, SessionDep); app.modules.notification.infrastructure.push (enabled, SqlPushSubscriptions); FastAPI; Pydantic.

## Interface
- router is the APIRouter with prefix /notifications and tag notifications. [router.py:router]
- GET /notifications/push: needs a signed-in user. Returns 200 with public_key (null when push is off) and devices, the caller's number of subscribed devices. [router.py:push_status] [router.py:PushStatusRead]
- POST /notifications/push/subscriptions: needs a signed-in user. Body: endpoint and keys. Returns 204. An invalid body or unknown push host fails validation. [router.py:subscribe] [router.py:PushSubscribe]
- POST /notifications/push/unsubscribe: needs a signed-in user. Body: endpoint. Returns 204, also when no such subscription exists. [router.py:unsubscribe] [router.py:PushUnsubscribe]
- PushKeys is the body part with the browser's p256dh and auth keys. [router.py:PushKeys]

## Invariants
- The endpoint must use https and its host must be one of PUSH_HOSTS or a subdomain of one. This stops the server from being made to call internal hosts (SSRF). [router.py:PUSH_HOSTS] [router.py:PushSubscribe._known_push_service]
- Allowed push hosts are fcm.googleapis.com, push.services.mozilla.com, notify.windows.com and push.apple.com. [router.py:PUSH_HOSTS]
- Length limits: endpoint at most 1000 characters, p256dh 20 to 120, auth 8 to 40. [router.py:PushSubscribe] [router.py:PushUnsubscribe] [router.py:PushKeys]
- Every route acts only on the caller: the user id comes from CurrentUserId, never from the body. [router.py:push_status] [router.py:subscribe] [router.py:unsubscribe]
- subscribe does not check whether push is enabled; only push_status reports it. [router.py:subscribe] [router.py:push_status]

## Side Effects
- Adds or moves a subscription in push_subscriptions; the commit happens in SqlPushSubscriptions. [router.py:subscribe]
- Deletes the caller's subscription from push_subscriptions; the commit happens in SqlPushSubscriptions. [router.py:unsubscribe]
- Reads the setting vapid_public_key. [router.py:push_status]

## Verification
- Run: `cd backend && uv run pytest tests/test_push.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
