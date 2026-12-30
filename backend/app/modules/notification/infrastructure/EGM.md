# Notification / Infrastructure

## Overview
Storage and delivery of reminders. models.py defines the tables for in-app notifications and for browser push subscriptions. push.py stores and removes subscriptions and sends Web Push messages signed with VAPID keys.

Depends on: app.core.db (Base, UUIDPk, created_at, one_of); app.core.config (settings); Tables users and inventory_entries, through foreign keys; SQLAlchemy async session; pywebpush; External browser push services.

## Interface
- Notification maps the table notifications. Key columns: user_id, inventory_entry_id (nullable), type, message, is_read (default false), scheduled_at. [models.py:Notification]
- PushSubscription maps the table push_subscriptions. Key columns: user_id, endpoint (unique), p256dh, auth, created_at. [models.py:PushSubscription]
- NOTIFICATION_TYPES lists the allowed types: expiry_reminder, spoilage_alert, recheck_reminder, system. [models.py:NOTIFICATION_TYPES]
- enabled tells whether push is configured on this server. [push.py:enabled]
- SqlPushSubscriptions stores the devices of a user. Methods: save, remove, count. [push.py:SqlPushSubscriptions.save] [push.py:SqlPushSubscriptions.remove] [push.py:SqlPushSubscriptions.count]
- WebPushSender is a callable (user_id, message) that sends one message to every device of the user. message maps a language code to text. `[push.py:WebPushSender.__call__]`

## Invariants
- A check constraint limits notification type to NOTIFICATION_TYPES. The column holds at most 20 characters. [models.py:Notification] [models.py:NOTIFICATION_TYPES]
- Deleting a user deletes their notifications and push subscriptions. Deleting an inventory entry deletes its notifications. [models.py:Notification] [models.py:PushSubscription]
- An endpoint is unique across all users. save deletes any existing row with the same endpoint first, so the device moves to the user who subscribed last. [models.py:PushSubscription] [push.py:SqlPushSubscriptions.save]
- Key columns are limited to 120 characters for p256dh and 40 for auth. [models.py:PushSubscription]
- remove deletes only when both the user id and the endpoint match, so a user cannot remove another user's device. [push.py:SqlPushSubscriptions.remove]
- Push is off unless both VAPID keys are set. The sender then returns without doing anything. [push.py:enabled] `[push.py:WebPushSender.__call__]`
- A 403, 404 or 410 answer from the push service deletes that subscription. Other WebPushException failures are logged and the remaining devices are still tried. `[push.py:WebPushSender.__call__]`
- A network error of the HTTP client (requests.RequestException: DNS, timeout, refused) is logged too, and the remaining devices are still tried. `[push.py:WebPushSender.__call__]`
- save keeps the newest MAX_DEVICES (10) subscriptions of the user and deletes older ones, so a script cannot make every reminder fan out to thousands of endpoints. [push.py:MAX_DEVICES] [push.py:SqlPushSubscriptions.save]
- message must contain the key en; it is used as the body. All languages are sent together in texts. `[push.py:WebPushSender.__call__]`
- Devices are sent to one after another. Each message lives 12 hours at the push service and each request has a 10 second timeout. `[push.py:WebPushSender.__call__]`

## Side Effects
- Deletes from and inserts into push_subscriptions, and commits the given session itself. [push.py:SqlPushSubscriptions.save] [push.py:SqlPushSubscriptions.remove]
- Sends HTTP requests to the browser's push service in a worker thread. `[push.py:WebPushSender.__call__]`
- Deletes dead subscriptions and commits the session after all devices were tried. `[push.py:WebPushSender.__call__]`
- Reads the settings vapid_public_key, vapid_private_key and vapid_subject. [push.py:enabled] `[push.py:WebPushSender.__call__]`
- Logs a warning with the first 60 characters of the endpoint when a send fails for another reason. `[push.py:WebPushSender.__call__]`

## Verification
- Run: `cd backend && uv run pytest tests/test_push.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
