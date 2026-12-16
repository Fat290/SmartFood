# Identity / Domain

## Overview
The identity domain without any database or web code. entities.py holds frozen dataclasses, the allowed equipment and role values, and the invite-code helpers. body.py holds the body data and the kcal suggestion made from it. repositories.py holds the Protocol ports that the infrastructure layer implements.

Depends on: the Python standard library only.

## Interface
- Equipment (Literal) and EQUIPMENT (tuple): pan, airfryer, microwave, steamer, ricecooker, hob, oven. [entities.py:Equipment] [entities.py:EQUIPMENT]
- HouseholdRole: owner or member. [entities.py:HouseholdRole]
- CODE_LENGTH is 6. new_invite_code() makes a random code. normalize_code() cleans what the user typed. [entities.py:CODE_LENGTH] [entities.py:new_invite_code] [entities.py:normalize_code]
- default_household_name(full_name) gives the name of a new household, from the owner's name. [entities.py:default_household_name]
- UserAccount: identity, email (contact, never changed), household_id, household_role, kitchen_profile, consent_store_crops, avatar_url and reminder settings. [entities.py:UserAccount]
- Identity: one way to sign in (provider password or google, subject, its own email, email_verified, password_hash). AuthMethod password | sso, method_of(provider). [entities.py:Identity] [entities.py:method_of]
- Household has id, name, invite_code and a list of Member. Member.joined_at is the account creation time, not the join time. [entities.py:Household] [entities.py:Member]
- GoogleIdentity: sub, email and name from a verified Google token. [entities.py:GoogleIdentity]
- UserRepository port: get, get_by_email, add, update, body, set_body, commit. IdentityRepository port: of_user, find, add, update, delete and the pending sign-ups (set_pending, get_pending, count_pending_try, delete_pending), commit. [repositories.py:UserRepository] [repositories.py:IdentityRepository]
- HouseholdRepository port: create, get, find_by_code, rename, regenerate_code, set_member, delete. [repositories.py:HouseholdRepository]
- AccountData port: lock, photos, hand_over, delete_user. It covers what account deletion touches in other contexts. [repositories.py:AccountData]
- Session (with auth_method and idp) and ResetCode (purpose reset or verify): one sign-in on one device, and the open mailed code. SessionRepository port stores both; delete_all can keep one session and take one method only. PendingSignup: a sign-up waiting for its code. [sessions.py:Session] [sessions.py:ResetCode] [sessions.py:SessionRepository] [sessions.py:PendingSignup]
- Device: a signed-in device as its owner sees it. browser and system are read from its user agent; None when unknown. [sessions.py:Device]
- BodyProfile: height, weight, birth year, sex and activity, each optional. suggest_kcal(body, year) returns KcalSuggestion(lose, keep, gain) or None. [body.py:BodyProfile] [body.py:KcalSuggestion] [body.py:suggest_kcal]

## Invariants
- Entities are frozen dataclasses. Change data through a repository and read it again. [entities.py:UserAccount] [entities.py:Member] [entities.py:Household] [entities.py:GoogleIdentity]
- Invite codes are 6 characters from a 31-character alphabet without 0, O, 1, I and L. They are made with the secrets module. [entities.py:new_invite_code] [entities.py:_CODE_ALPHABET]
- normalize_code trims, upper-cases and removes spaces and dashes. Call it before a code lookup. [entities.py:normalize_code]
- The default household name uses at most the first 70 characters of the full name. The households.name column allows 80. [entities.py:default_household_name]
- Reminder defaults are 2 days before and hour 8. They match the server defaults in the users table. [entities.py:UserAccount]
- Only UserRepository has commit. The AccountData contract says same transaction and no commit. [repositories.py:UserRepository] [repositories.py:AccountData]
- An account without a password identity can only sign in with Google; every account keeps at least one identity. [entities.py:Identity]
- suggest_kcal (Mifflin-St Jeor) gives nothing while a figure is missing or the person may be under 18. Levels are 300 kcal apart, rounded to 50, never under 1,200 (women) or 1,500 (men). Below BMI 18.5 lose is None. [body.py:suggest_kcal]
- Body data is health data. Only its owner reads it; it never goes to another member or into a prompt. [repositories.py:UserRepository]

## Side Effects
- None

## Verification
- Run: `cd backend && uv run pytest tests/test_households.py tests/test_profile.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
