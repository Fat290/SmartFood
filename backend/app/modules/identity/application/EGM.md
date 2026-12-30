# Identity / Application

## Overview
The use cases for accounts and households, all in use_cases.py. Each one is an async function that receives repository ports, checks the rules, commits once and returns domain entities. Work in the inventory context (default storage, moving stock) is passed in as callables, so this layer does not import inventory.

Depends on: app.core.exceptions; app.core.security (password hashing and JWT); app.modules.identity.domain.

## Interface
- StorageInitializer: async callable (household_id) that gives a new household its default storage. StockMover: async callable (from_id, to_id) that moves stock between households. Neither may commit. [use_cases.py:StorageInitializer] [use_cases.py:StockMover]
- start_signup(identities, email, full_name, password) keeps a pending sign-up and returns the code to mail, or None when the email already has a verified password. verify_email(users, households, identities, sessions, init_storage, email, code) finishes a sign-up (new account, or a password for the account with that email) or verifies a legacy password, and returns the UserAccount; one InvalidInput for every failure. [use_cases.py:start_signup] [use_cases.py:verify_email]
- login(identities, email, password) returns the password Identity; the caller refuses one whose email_verified is false (EmailNotVerified, 403 `email_unverified`). [use_cases.py:login] [use_cases.py:EmailNotVerified]
- login(users, email, password) returns the UserAccount. Raises Unauthorized on any failure. [use_cases.py:login]
- google_login(users, households, identities, sessions, init_storage, google) takes a verified GoogleIdentity. It finds, links or creates the account and returns (UserAccount, removed), removed meaning an unverified password was dropped. link_google(identities, user, google, demo_email) and remove_method(identities, sessions, user, provider, current, demo_email) serve Settings. [use_cases.py:google_login] [use_cases.py:link_google] [use_cases.py:remove_method]
- start_session(sessions, user_id, user_agent) returns Tokens(access, refresh). refresh_session(sessions, token, user_agent) swaps a refresh token for a new pair or raises Unauthorized. end_session(sessions, token) deletes the session and never fails. [sessions.py:start_session] [sessions.py:refresh_session] [sessions.py:end_session]
- account_of(users, identities, email) finds the account an email signs in to: its password's email (which may differ from the account's own), else the account's email. start_password / confirm_password (use_cases) add email + password to an account without one, any email, proved by a mailed code; 409 when the email signs in to another account.
- new_reset_code(users, identities, sessions, email) returns a 6-digit code to mail, or None (no account, the demo account, or another open code of the account: a sign-up or a Settings change, which anyone asking for a reset would otherwise void); new_code(sessions, user_id, purpose) makes a reset or verify code. reset_password(users, identities, sessions, email, code, password) returns the UserAccount or raises InvalidInput; it adds a first password to a Google-only account. [sessions.py:new_reset_code] [sessions.py:new_code] [sessions.py:reset_password]
- list_devices(sessions, user, current), end_device(sessions, user, session_id): where the account is signed in, and signing one out (NotFound when it is not this user's). current_id(token) says which session a refresh token belongs to. [sessions.py:list_devices] [sessions.py:end_device] [sessions.py:current_id]
- change_password(identities, sessions, user, current, old, new) raises InvalidInput on a wrong old password or a Google-only account. [sessions.py:change_password]
- get_me returns the account or raises NotFound. update_me changes the fields sent and returns the account. [use_cases.py:get_me] [use_cases.py:update_me]
- update_kitchen_profile merges the given keys into the stored profile and returns the merged dict. [use_cases.py:update_kitchen_profile]
- set_avatar(users, user_id, url) returns the URL it replaces; the caller deletes that photo. set_body(users, user_id, body) replaces the body data. [use_cases.py:set_avatar] [use_cases.py:set_body]
- get_household returns the caller's household with its members, or raises NotFound. [use_cases.py:get_household]
- rename_household and regenerate_invite_code are for the owner only and return the fresh Household. [use_cases.py:rename_household] [use_cases.py:regenerate_invite_code]
- join_household(users, households, move_stock, user_id, code) returns the joined Household. [use_cases.py:join_household]
- leave_household and remove_member move one person into a new household. Leave returns the leaver's new household; remove returns the owner's household. [use_cases.py:leave_household] [use_cases.py:remove_member]
- delete_account(users, households, data, user_id, email, demo_email) returns (the household left, photo URLs). The caller must delete those photos after the commit. [use_cases.py:delete_account]

## Invariants
- Every new account gets its own household and default storage in the same transaction as the user row. [use_cases.py:_new_account]
- Emails are lower-cased before lookup and storage. The account is its id; a password identity's subject is the account's email, Google's is its sub. [use_cases.py:verify_email] [use_cases.py:login]
- Login gives one message for an unknown email, a Google-only account and a wrong password, so it does not reveal which emails exist. [use_cases.py:login]
- Google login looks up by its sub first, then by the account email. An account already linked to another Google account raises Conflict. [use_cases.py:google_login]
- Joining Google to an existing email account keeps a verified password. An unverified one (made before 2026-12-16, when sign-up sent no code) is deleted with the sessions that signed in with a password, and its owner is mailed. Nothing touches an account before a sign-up's code comes back. [use_cases.py:google_login] [use_cases.py:verify_email]
- Removing a method keeps at least one and signs out that method's other sessions. The demo account can neither link nor remove. [use_cases.py:remove_method]
- A refresh token works once and only its SHA-256 is stored. A used one deletes the whole session, except within 30 seconds of the swap (two tabs at once), when it gives an access token and no refresh token. [sessions.py:refresh_session]
- A reset code lives 15 minutes and dies after 5 wrong tries; it is hashed like a password. A reset deletes the code and every session of the user. Every failure has one message. [sessions.py:reset_password]
- A changed password deletes every session of the user but the one asking. [sessions.py:change_password]
- The demo account is shared by strangers: it lists only the device asking, and refuses to sign a device out or change its password (Forbidden). [sessions.py:list_devices] [sessions.py:end_device] [sessions.py:change_password]
- current_id proves nothing. Use it only to pick one of the signed-in user's own sessions. [sessions.py:current_id]
- update_me with no changes writes and commits nothing. Profile keys that were not sent keep their stored value. [use_cases.py:update_me] [use_cases.py:update_kitchen_profile]
- Only a user with household_role owner can rename, regenerate the code or remove a member; others get Forbidden. [use_cases.py:_owner]
- Joining needs the owner role and no other members in the caller's household; otherwise Conflict. An unknown code is NotFound. Joining your own household is Conflict. [use_cases.py:join_household]
- Join order matters: make the user a member of the target, move the stock, then delete the old household, then commit. [use_cases.py:join_household]
- An owner with other members cannot leave (Conflict). Someone alone cannot leave (InvalidInput). [use_cases.py:leave_household] [use_cases.py:_detach]
- A detached member becomes owner of a new household with default storage, and the stock stays behind. If the member was an owner, the first remaining member becomes owner. [use_cases.py:_detach]
- The owner cannot remove themselves (InvalidInput). The target must be in the same household, otherwise NotFound. [use_cases.py:remove_member]
- Account deletion needs the account's own email typed again (trimmed, lower-cased); a mismatch is InvalidInput. The demo account is refused with Forbidden. [use_cases.py:delete_account]
- Deletion order: lock the household, read it, promote the first remaining member if no owner is left, collect photos, hand over food, delete the user, delete the household if empty, commit. [use_cases.py:delete_account]
- Use cases own the commit, through users.commit(). It also covers household, storage and account-data writes, so all ports must share one session. [use_cases.py:register] [use_cases.py:join_household] [use_cases.py:delete_account]

## Side Effects
- Writes users and households through the repository ports, then commits. [use_cases.py:register] [use_cases.py:rename_household]
- Creates or moves inventory storage and stock through the injected callables. [use_cases.py:_new_account] [use_cases.py:join_household] [use_cases.py:_detach]
- Deletes the user, reassigns their food and may delete the household, through AccountData and HouseholdRepository. [use_cases.py:delete_account]
- Creates a JWT in start_session and refresh_session. Login itself writes nothing; start_session adds an auth_sessions row. [sessions.py:start_session] [sessions.py:refresh_session]

## Verification
- Run: `cd backend && uv run pytest tests/test_households.py tests/test_delete_account.py tests/test_sessions.py tests/test_profile.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
