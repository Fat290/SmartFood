# Identity / Interfaces

## Overview
The HTTP layer of the identity context. router.py defines three routers (auth, users, households), builds the repositories from the request session, calls the use cases, sets the session cookie and publishes live events. schemas.py holds the Pydantic request and response models with their validation limits. app/main.py mounts all routes under /api/v1.

Depends on: app.core.events; app.core.config; app.core.deps; app.core.rate_limit; app.modules.identity.application; app.modules.identity.domain; app.modules.identity.infrastructure; app.modules.inventory.infrastructure.repository (SqlStorageRepository, SqlRecordRepository); app.modules.recognition.infrastructure (get_storage, clean_image, square); FastAPI; Pydantic; SQLAlchemy (AsyncSession).

## Interface
- auth_router (/auth), users_router (/users) and households_router (/households) are the three exported routers. [router.py:auth_router] [router.py:users_router] [router.py:households_router]
- POST /auth/register: no auth, 202, the same for every email. Mails a code (or, to an address with a verified password, a notice) after answering. 422 invalid body, 429 rate limit, 503 the server cannot mail. [router.py:register]
- POST /auth/verify-email: no auth, 200 and signed in. 422 wrong or expired code. [router.py:verify_email]
- POST /auth/login: no auth, 200. 401 wrong email or password, 429 rate limit. [router.py:login]
- POST /auth/login: 403 `email_unverified` for a right password never verified, after mailing a code. [router.py:login]
- POST /auth/google: no auth, 200, an sso session. 401 invalid token or unverified email, 409 account linked to another Google account, 422 Google not configured. [router.py:google_login]
- POST /auth/google/link (auth, UserRead; 409 Google account used elsewhere or one already linked) and DELETE /auth/methods/{provider} (auth, UserRead; 404 not linked, 422 the last one). [router.py:link_google] [router.py:remove_method]
- POST /auth/logout: no auth, 204. Deletes the session of the refresh cookie and clears both cookies. [router.py:logout]
- POST /auth/refresh: refresh cookie, 204 with new cookies. 401 when the session is over. [router.py:refresh]
- GET /auth/options: no auth. password_reset says whether the server can mail a code. [router.py:options]
- POST /auth/forgot-password: no auth, always 204 (429 after 5 codes per email an hour, RESET_MAILS, its own counter so a stranger cannot use up the account's other mails). The code is made and mailed after the answer. [router.py:forgot_password]
- POST /auth/reset-password: no auth, 200 and signed in. 422 wrong or expired code. [router.py:reset_password]
- POST /auth/change-password: CurrentUserId, 204. 422 wrong current password, 403 demo account, 429 rate limit. [router.py:change_password]
- GET /auth/sessions: CurrentUserId, 200. The devices signed in, with current on the one asking. DELETE /auth/sessions/{session_id}: 204, 404 not yours, 403 demo account. [router.py:list_sessions] [router.py:end_session]
- GET /users/me: CurrentUserId, 200. [router.py:read_me]
- PATCH /users/me: CurrentUserId, 200. Changes name, crop consent, reminder settings or `onboarded` (the first-run profile questions finished or put off). 403 for a new name on the demo account. [router.py:update_me]
- POST /users/me/avatar: CurrentUserId, multipart, 200. DELETE: 204. 413 larger than 10 MB, 422 not a photo, 403 demo account. [router.py:upload_avatar] [router.py:delete_avatar]
- The shared demo account cannot change what other visitors see of it (name, picture, kitchen name, invite code, members, leaving): NotDemo answers 403. [router.py:_not_demo] [router.py:NotDemo]
- GET and PUT /users/me/body: CurrentUserId, 200. Body data with the kcal/day it suggests. [router.py:read_body] [router.py:save_body]
- POST /users/me/body/kcal: CurrentUserId, 200. The kcal/day the figures sent would suggest, stored nowhere; null while one is missing or under 18. [router.py:preview_kcal]
- GET /users/me/stats: CurrentUserId, 200. How many foods this person used up and threw away. [router.py:read_stats]
- POST /users/me/delete: CurrentUserId, 204. Deletes the account. 422 wrong email, 403 demo account. [router.py:delete_me]
- GET /users/me/kitchen-profile: CurrentUserId, 200. [router.py:read_kitchen_profile]
- PATCH /users/me/kitchen-profile: CurrentUserId, 200. Changes only the fields sent. [router.py:update_kitchen_profile]
- GET /households/me/events: CurrentHouseholdId, 200, text/event-stream. Live changes of the kitchen. [router.py:household_events]
- GET /households/me: CurrentUserId, 200. Household with invite code and members. [router.py:read_household]
- PATCH /households/me: CurrentUserId, owner only, 200. Renames. 403 not owner. [router.py:rename_household]
- POST /households/me/invite-code: CurrentUserId, owner only, 200. New code. 403 not owner. [router.py:regenerate_invite_code]
- POST /households/join: CurrentUserId, 200. 404 unknown code, 409 already in it, not an owner, or has members, 429 rate limit. [router.py:join_household]
- POST /households/me/leave: CurrentUserId, 200, returns the new household. 409 owner with members, 422 only member. [router.py:leave_household]
- DELETE /households/me/members/{member_id}: CurrentUserId, owner only, 200. 403 not owner, 404 not in household, 422 removing yourself. [router.py:remove_member]
- LOGINS, LOGIN_FAILS, JOINS and REGISTRATIONS are the in-process rate limits. [router.py:LOGINS] [router.py:LOGIN_FAILS] [router.py:JOINS] [router.py:REGISTRATIONS]
- Request models: RegisterRequest, VerifyEmailRequest, LoginRequest, GoogleLoginRequest, UserUpdate, AccountDeletion, HouseholdUpdate, JoinRequest, KitchenProfileUpdate, ChangePasswordRequest, BodyProfileIn. [schemas.py:RegisterRequest] [schemas.py:LoginRequest] [schemas.py:GoogleLoginRequest] [schemas.py:UserUpdate] [schemas.py:AccountDeletion] [schemas.py:HouseholdUpdate] [schemas.py:JoinRequest] [schemas.py:KitchenProfileUpdate]
- Response models: AuthResponse (access_token, token_type, user), UserRead, HouseholdRead, MemberRead, KitchenProfile, DeviceRead, BodyProfileRead, UsageStats. The advisory routers also import KitchenProfile. [schemas.py:AuthResponse] [schemas.py:UserRead] [schemas.py:HouseholdRead] [schemas.py:MemberRead] [schemas.py:KitchenProfile]

## Invariants
- Login limit: 10 attempts per lower-case email and client IP in 15 minutes (login, verify-email, password/confirm), so nobody can lock an account out from their own address; successful ones count too. Wrong passwords for one email from every address together: at most 100 an hour (LOGIN_FAILS), which a right password does not use up. [router.py:LOGINS] [router.py:LOGIN_FAILS] [router.py:login]
- Join limit: 10 codes per user per hour. Registration limit: settings.register_hourly_limit per client IP per hour. [router.py:JOINS] [router.py:REGISTRATIONS]
- Both cookies are httpOnly and SameSite=Lax, and Secure only when env is production; the refresh cookie is sent to /api/v1/auth only. Both last refresh_expire_days: an expired access token must arrive to get its 401. Clearing uses the same attributes. [router.py:_set_cookies] [router.py:_signed_out]
- Password hashes and Google subs never leave the API. The client gets has_password, google_linked and methods (provider, email, email_verified). Devices carry auth_method and idp, and the JWT has auth_method and idp claims. [router.py:_user] [schemas.py:UserRead] [schemas.py:DeviceRead]
- A profile picture is a 256 px square without metadata, under a new name each time because browsers and the CDN keep a URL; the old one is deleted. Everyone in the kitchen sees it. [router.py:upload_avatar]
- PUT /users/me/body replaces everything: a figure left out is forgotten. No other route and no prompt reads body data. [router.py:save_body] [router.py:read_body]
- A device signed out from afar still works for the up to 15 minutes its access token lives. [router.py:end_session]
- Google token verification runs in a thread, because it blocks. [router.py:google_login]
- Account deletion is POST, not DELETE, because some proxies drop the body of a DELETE. [router.py:delete_me]
- Photos are deleted in a background task after the account is gone. One failed delete is logged and the rest continue. [router.py:delete_me] [router.py:_drop_photos]
- Events are published only after the use case has committed. Join, leave, delete and remove publish; rename and new invite code do not. [router.py:join_household] [router.py:leave_household] [router.py:remove_member] [router.py:delete_me]
- The event stream keeps the household read at connect time. Clients must reconnect after joining or leaving. [router.py:household_events]
- Name: trimmed, 2-60 characters. Email: valid, at most 120. New password: 8-64 characters, no space at the start or end. [schemas.py:FullName] [schemas.py:Email] [schemas.py:NewPassword]
- Login only limits the password to 1-128 characters, so accounts older than the sign-up rules still work. [schemas.py:LoginRequest]
- UserUpdate and KitchenProfileUpdate reject unknown fields. PATCH /users/me ignores null values. [schemas.py:UserUpdate] [schemas.py:KitchenProfileUpdate] [router.py:update_me]
- Reminder days are 1-3 and the reminder hour is 0-23. The database checks the same ranges. [schemas.py:UserUpdate]
- Profile limits: household_size 1-20, daily_kcal_target 800-6000. diet, tastes and allergies: 20 items of 60 characters. goals: 10 items of 80. [schemas.py:KitchenProfileUpdate]
- The profile PATCH stores an explicit null. Null is valid on read only for daily_kcal_target, but the update model also accepts it for the other fields, where reading the profile then fails validation. [router.py:update_kitchen_profile] [schemas.py:KitchenProfileUpdate] [schemas.py:KitchenProfile]
- Household name is 1-80 characters. A typed invite code is 6-10 characters, which leaves room for dashes. Google id_token needs at least 20. [schemas.py:HouseholdUpdate] [schemas.py:JoinRequest] [schemas.py:GoogleLoginRequest]
- KitchenProfile ignores unknown stored keys on read. household_size defaults to 2. [schemas.py:KitchenProfile]
- The comment above the SqlStorageRepository import says inventory never imports identity. That is out of date: the inventory repository imports the identity User model. Take care not to turn this into an import cycle. [router.py:SqlStorageRepository] [../../inventory/infrastructure/repository.py:User]

## Side Effects
- Database writes and commits happen through the use cases, in the request session. [router.py:_repos]
- Sets both cookies on verify-email, login, Google login, refresh and password reset. Clears them on logout and account deletion. [router.py:_set_cookies] [router.py:_signed_out]
- Publishes household events: joined, left, removed. [router.py:join_household] [router.py:leave_household] [router.py:delete_me] [router.py:remove_member]
- Deletes photos from object storage in a background task and logs failures. [router.py:_drop_photos]
- Keeps rate-limit counters in process memory. [router.py:LOGINS] [router.py:LOGIN_FAILS] [router.py:JOINS] [router.py:REGISTRATIONS]
- The kitchen's live events stream checks every PING_SECONDS that the caller still lives in that kitchen (a fresh session), and ends when they were removed, left or deleted. [router.py:household_events]
- Reads settings: register_hourly_limit, refresh_expire_days, env, demo_user_email. [router.py:REGISTRATIONS] [router.py:_set_cookies] [router.py:delete_me]
- Calls Google through google.verify_token. [router.py:google_login]

## Verification
- Run: `cd backend && uv run pytest tests/test_households.py tests/test_delete_account.py tests/test_security.py tests/test_sessions.py tests/test_profile.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
