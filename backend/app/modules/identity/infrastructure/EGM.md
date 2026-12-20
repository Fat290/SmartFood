# Identity / Infrastructure

## Overview
The database and Google adapters of the identity context. models.py defines the households and users tables, and repository.py implements the user and household ports on them. account_data.py handles the cross-context work of deleting an account, and google.py verifies Google ID tokens.

Depends on: app.core.db; app.core.config; app.core.exceptions; app.modules.identity.domain; app.modules.inventory.infrastructure.models; app.modules.recognition.infrastructure.models; app.modules.advisory.infrastructure.models; SQLAlchemy (async, PostgreSQL JSONB); google-auth / Google certificate endpoint.

## Interface
- Household, table households: id (UUID), name (80), invite_code (12, unique), created_at. [models.py:Household]
- User, table users: id, full_name (120), email (320, unique), household_id, household_role, kitchen_profile (JSONB), consent_store_crops, avatar_url (nullable), reminder_days_before, reminder_hour, onboarded (false only for an account that has not seen the first-run questions; set true for every account that existed on 2026-12-20), created_at. Other contexts import it directly. [models.py:User]
- AuthIdentity, table auth_identities: user_id (cascade), provider, subject, email, email_verified, password_hash; unique (provider, subject) and (user_id, provider). PendingSignupRow, table pending_signups: email, full_name, password_hash, code_hash, expires_at, tries. auth_sessions has auth_method and idp, password_resets a purpose. [models.py:AuthIdentity] [models.py:PendingSignupRow]
- HOUSEHOLD_ROLES: the values allowed by the role check constraint. [models.py:HOUSEHOLD_ROLES]
- BodyRow, table body_profiles: one optional row per user with height, weight, birth year, sex and activity. auth_sessions.user_agent names the device. [models.py:BodyRow]
- SqlUserRepository(session) implements get, get_by_email, add, update, body, set_body and commit. SqlIdentityRepository(session) implements the identity port; get_pending locks the row. [repository.py:SqlUserRepository] [repository.py:SqlIdentityRepository]
- SqlHouseholdRepository(session) implements create, get, find_by_code, rename, regenerate_code, set_member and delete. [repository.py:SqlHouseholdRepository]
- SqlAccountData(session) implements lock, photos, hand_over and delete_user. [account_data.py:SqlAccountData]
- SqlSessionRepository(session) implements the sessions and reset codes over auth_sessions and password_resets; get and get_code lock the row. [sessions.py:SqlSessionRepository]
- mail.send(to, kind, language, code) sends a reset code, a verify code, an "exists" notice or an "unlinked" notice over SMTP with STARTTLS and blocks. Without an account set it logs the code, never in production. mail.available() says whether a reset or a password sign-up can be offered. [mail.py:send] [mail.py:available]
- verify_token(token) returns a GoogleIdentity. It raises InvalidInput when Google is not configured and Unauthorized for a bad token or an unverified email. [google.py:verify_token]

## Invariants
- Each user has exactly one household: household_id is required. The foreign key is RESTRICT, so a household can be deleted only when it has no users. [models.py:User]
- Check constraints: household_role is owner or member, reminder_days_before is 1 to 3, reminder_hour is 0 to 23. [models.py:User]
- Server defaults: role owner, empty profile, no crop consent, reminder 2 days before at hour 8. [models.py:User]
- email, invite_code and (provider, subject) are unique in the database. [models.py:User] [models.py:Household] [models.py:AuthIdentity]
- Repository methods do not commit, except SqlUserRepository.commit. All repositories of one use case must share the session. [repository.py:SqlUserRepository.commit] [repository.py:SqlHouseholdRepository]
- update and set_member are bulk SQL updates. The get methods use populate_existing, so a read after them returns fresh rows. [repository.py:SqlUserRepository.get] [repository.py:SqlHouseholdRepository.get] [repository.py:SqlHouseholdRepository.set_member]
- get_by_email compares exactly and does not lower-case. Callers must pass a lower-case email. [repository.py:SqlUserRepository.get_by_email]
- Members are ordered by account creation, oldest first. Owner succession depends on this order. [repository.py:SqlHouseholdRepository.get]
- regenerate_code retries a unique clash up to 5 times, each in a savepoint, then raises RuntimeError. create makes one code and does not retry. [repository.py:SqlHouseholdRepository.regenerate_code] [repository.py:SqlHouseholdRepository.create]
- lock takes a row lock (FOR UPDATE) on the household, so two members deleting accounts at once wait for each other. [account_data.py:SqlAccountData.lock]
- hand_over gives the user's entries, usage records and waste records to another person in the entry's household: the owner first, then the oldest account. This includes households the user left earlier. [account_data.py:SqlAccountData.hand_over]
- Rows in a household with no other person are not handed over. [account_data.py:SqlAccountData.hand_over]
- Body data is in its own table, so no query on users and no household read can carry it along. An empty profile leaves no row, and the row goes with the account. [models.py:BodyRow] [repository.py:SqlUserRepository.set_body]
- Call photos and hand_over before delete_user. The photo URLs come from the user's rows, and the entry foreign key would delete food with the account. [account_data.py:SqlAccountData.photos] [account_data.py:SqlAccountData.hand_over] [account_data.py:SqlAccountData.delete_user]
- verify_token is blocking: run it in a thread. The token must be issued for google_client_id and its email must be verified. The email is lower-cased; a missing name falls back to the part before @. [google.py:verify_token]

## Side Effects
- Inserts, updates and deletes households, and inserts and updates users. create and add flush. [repository.py:SqlHouseholdRepository] [repository.py:SqlUserRepository]
- Commits the session in commit only. [repository.py:SqlUserRepository.commit]
- Updates user_id on inventory entries, usage records and waste records. [account_data.py:SqlAccountData.hand_over]
- Deletes the users row. The class docstring says scans, meals, conversations, notifications and push devices go by foreign-key cascade. [account_data.py:SqlAccountData.delete_user] [account_data.py:SqlAccountData]
- Reads photo URLs from the profile picture, scans, detections, meal logs and cook ideas. It does not delete files. [account_data.py:SqlAccountData.photos]
- HTTPS call to Google for its certificates on every verify (not cached). Reads settings.google_client_id. [google.py:verify_token] [google.py:_transport]

## Verification
- Run: `cd backend && uv run pytest tests/test_households.py tests/test_delete_account.py tests/test_profile.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
