"""Ways into one account (user decision 2026-12-16): a verified password and Google, linked and removed in Settings."""

import uuid
from collections.abc import AsyncIterator

import httpx
import jwt
import pytest
from sqlalchemy import select

from app.core.config import settings
from app.core.db import SessionLocal
from app.core.deps import REFRESH_COOKIE
from app.core.exceptions import Forbidden
from app.modules.identity.application import use_cases
from app.modules.identity.domain.entities import GoogleIdentity, UserAccount
from app.modules.identity.infrastructure import google
from app.modules.identity.infrastructure.models import User
from tests.accounts import SENT, code_for, confirm, delete_accounts, sign_up, unverify
from tests.test_security import client  # noqa: F401  # the shared HTTP fixture
from tests.test_sessions import browser, renew

BODY = {"full_name": "Methods", "password": "secret123"}


@pytest.fixture
async def emails() -> AsyncIterator[list[str]]:
    """Throw-away addresses; their accounts are deleted afterwards."""
    made: list[str] = []
    yield made
    await delete_accounts(*made)


def address(emails: list[str]) -> str:
    emails.append(f"m-{uuid.uuid4().hex[:10]}@example.com")
    return emails[-1]


@pytest.fixture
def tokens(monkeypatch: pytest.MonkeyPatch) -> dict[str, GoogleIdentity]:
    """Google ID tokens the fake verifier knows."""
    known: dict[str, GoogleIdentity] = {}
    monkeypatch.setattr(google, "verify_token", lambda token: known[token])
    return known


async def exists(email: str) -> bool:
    async with SessionLocal() as s:
        return await s.scalar(select(User.id).where(User.email == email)) is not None


def claims(r: httpx.Response) -> dict[str, str]:
    return jwt.decode(r.json()["access_token"], settings.jwt_secret, algorithms=["HS256"])


async def test_sign_up_waits_for_the_mailed_code(client: httpx.AsyncClient, emails: list[str]) -> None:  # noqa: F811
    email = address(emails)
    r = await client.post("/auth/register", json={**BODY, "email": email.upper()}, headers={"Accept-Language": "vi"})
    assert r.status_code == 202 and not await exists(email)  # nothing before the code
    ((to, kind, language, code),) = SENT
    assert (to, kind, language, len(code)) == (email, "verify", "vi", 6)
    assert (await client.post("/auth/login", json={"email": email, "password": "secret123"})).status_code == 401
    wrong = f"{(int(code) + 1) % 1_000_000:06d}"
    r = await client.post("/auth/verify-email", json={"email": email, "code": wrong})
    assert r.status_code == 422 and r.json()["detail"] == "Wrong or expired code"
    r = await client.post("/auth/verify-email", json={"email": email, "code": code})
    assert r.status_code == 200, r.text
    assert [(m["provider"], m["email"], m["email_verified"]) for m in r.json()["user"]["methods"]] == [("password", email, True)]
    assert claims(r)["auth_method"] == "password" and "idp" not in claims(r)
    assert (await client.post("/auth/verify-email", json={"email": email, "code": code})).status_code == 422  # used up
    (device,) = (await client.get("/auth/sessions")).json()
    assert device["auth_method"] == "password" and device["idp"] is None


async def test_a_sign_up_code_dies_after_five_wrong_tries(client: httpx.AsyncClient, emails: list[str]) -> None:  # noqa: F811
    email = address(emails)
    await client.post("/auth/register", json={**BODY, "email": email})
    code = code_for(email)
    wrong = f"{(int(code) + 1) % 1_000_000:06d}"
    for _ in range(5):
        assert (await client.post("/auth/verify-email", json={"email": email, "code": wrong})).status_code == 422
    assert (await client.post("/auth/verify-email", json={"email": email, "code": code})).status_code == 422
    assert not await exists(email)


async def test_sign_up_needs_a_server_that_can_mail(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    monkeypatch.setattr(settings, "env", "production")
    r = await client.post("/auth/register", json={**BODY, "email": "x@example.com"})
    assert r.status_code == 503


async def test_a_password_made_before_codes_signs_in_after_one(client: httpx.AsyncClient, emails: list[str]) -> None:  # noqa: F811
    email = address(emails)
    await sign_up(client, {**BODY, "email": email})
    await unverify(email)
    r = await client.post("/auth/login", json={"email": email, "password": "secret123"})
    assert r.status_code == 403 and r.json()["code"] == "email_unverified"
    r = await client.post("/auth/login", json={"email": email, "password": "wrong-pass1"})
    assert r.status_code == 401  # no code for a wrong password
    r = await client.post("/auth/verify-email", json={"email": email, "code": code_for(email)})
    assert r.status_code == 200 and r.json()["user"]["methods"][0]["email_verified"]
    assert (await client.post("/auth/login", json={"email": email, "password": "secret123"})).status_code == 200


async def test_signing_up_with_the_email_of_a_google_account_adds_a_password(
    client: httpx.AsyncClient, emails: list[str], tokens: dict[str, GoogleIdentity]  # noqa: F811
) -> None:
    email = address(emails)
    tokens["g" * 20] = GoogleIdentity(sub=uuid.uuid4().hex, email=email, name="Gia")
    r = await client.post("/auth/google", json={"id_token": "g" * 20})
    user = r.json()["user"]
    assert not user["has_password"] and claims(r)["auth_method"] == "sso" and claims(r)["idp"] == "google"
    google_refresh = client.cookies[REFRESH_COOKIE]
    async with browser() as phone:
        r = await sign_up(phone, {**BODY, "email": email})
        assert r.json()["user"]["id"] == user["id"] and r.json()["user"]["has_password"] and r.json()["user"]["google_linked"]
    assert (await renew(google_refresh)).status_code == 204  # the Google devices stay signed in


async def test_link_and_remove_ways_in(
    client: httpx.AsyncClient, emails: list[str], tokens: dict[str, GoogleIdentity]  # noqa: F811
) -> None:
    email, other = address(emails), address(emails)
    await sign_up(client, {**BODY, "email": email})
    sub = uuid.uuid4().hex
    tokens["a" * 20] = GoogleIdentity(sub=sub, email="someone.else@gmail.com", name="Me")
    assert (await client.post("/auth/google/link", json={"id_token": "a" * 20, "code": "123456"})).status_code == 422  # no code mailed
    r = await client.post("/auth/google/link", json={"id_token": "a" * 20, "code": await confirm(client, email)})
    assert r.status_code == 200, r.text
    assert [(m["provider"], m["email"]) for m in r.json()["methods"]] == [("password", email), ("google", "someone.else@gmail.com")]
    assert (await client.post("/auth/google/link", json={"id_token": "a" * 20, "code": "123456"})).status_code == 200  # already this one
    tokens["b" * 20] = GoogleIdentity(sub=uuid.uuid4().hex, email=email, name="Me")
    assert (await client.post("/auth/google/link", json={"id_token": "b" * 20, "code": "123456"})).status_code == 409  # one Google each
    async with browser() as stranger:  # a Google account that signs in to the app already is never linked
        await sign_up(stranger, {**BODY, "email": other})
        r = await stranger.post("/auth/google/link", json={"id_token": "a" * 20, "code": await confirm(stranger, other)})
        assert r.status_code == 409

    async with browser() as phone:  # Google finds the account by its sub, not by the email
        r = await phone.post("/auth/google", json={"id_token": "a" * 20})
        assert r.json()["user"]["email"] == email
        devices = {d["auth_method"]: d for d in (await client.get("/auth/sessions")).json()}
        assert devices["sso"]["idp"] == "google" and devices["password"]["current"]

        code = await confirm(phone, email)  # signed in with Google, the code still goes to the main email
        wrong = f"{(int(code) + 1) % 1_000_000:06d}"
        r = await client.post("/auth/methods/google/remove", json={"code": wrong})  # an open device is not enough
        assert r.status_code == 422 and r.json()["detail"] == "Wrong or expired code"
        r = await client.post("/auth/methods/google/remove", json={"code": code})
        assert r.status_code == 200 and [m["provider"] for m in r.json()["methods"]] == ["password"]
        assert (await phone.post("/auth/refresh")).status_code == 401  # signed in with Google: out
        assert (await client.post("/auth/refresh")).status_code == 204
    assert (await client.post("/auth/methods/google/remove", json={"code": code})).status_code == 404

    await client.post("/auth/google/link", json={"id_token": "a" * 20, "code": await confirm(client, email)})
    r = await client.post("/auth/methods/password/remove", json={"code": await confirm(client, email)})  # never removed
    assert r.status_code == 422 and r.json()["detail"] == "A password is not removed; change it instead"


async def test_the_shared_demo_account_keeps_its_ways_in() -> None:
    demo = UserAccount(uuid.uuid4(), "Demo", "demo@x", uuid.uuid4(), "owner", {}, False, None)  # type: ignore[arg-type]
    google_id = GoogleIdentity(sub="s", email="e", name="n")
    with pytest.raises(Forbidden):
        await use_cases.link_google(None, None, demo, google_id, "demo@x", "123456")  # type: ignore[arg-type]
    with pytest.raises(Forbidden):
        await use_cases.remove_method(None, None, demo, "password", None, "demo@x", "123456")  # type: ignore[arg-type]


async def test_a_google_account_adds_a_password_with_another_email(
    client: httpx.AsyncClient, emails: list[str], tokens: dict[str, GoogleIdentity]  # noqa: F811
) -> None:
    gmail, other, taken = address(emails), address(emails), address(emails)
    tokens["c" * 20] = GoogleIdentity(sub=uuid.uuid4().hex, email=gmail, name="Gia")
    me = (await client.post("/auth/google", json={"id_token": "c" * 20})).json()["user"]
    async with browser() as stranger:
        await sign_up(stranger, {**BODY, "email": taken})
        r = await stranger.post("/auth/password", json={"email": other, "password": "secret123"})
        assert r.status_code == 409  # it has a password already
    r = await client.post("/auth/password", json={"email": taken.upper(), "password": "secret123"})
    assert r.status_code == 409 and r.json()["detail"] == "This email already signs in to another account"

    r = await client.post("/auth/password", json={"email": other, "password": "secret123"}, headers={"Accept-Language": "vi"})
    assert r.status_code == 202, r.text
    code = code_for(other)
    assert (await client.post("/auth/verify-email", json={"email": other, "code": code})).status_code == 422  # no sign-up
    assert not await exists(other)
    wrong = f"{(int(code) + 1) % 1_000_000:06d}"
    assert (await client.post("/auth/password/confirm", json={"email": other, "code": wrong})).status_code == 422
    r = await client.post("/auth/password/confirm", json={"email": other, "code": code})
    assert r.status_code == 200, r.text
    assert r.json()["email"] == gmail and r.json()["has_password"]
    assert {(m["provider"], m["email"]) for m in r.json()["methods"]} == {("google", gmail), ("password", other)}

    async with browser() as phone:  # the added email signs in to this account, and its password can be reset
        r = await phone.post("/auth/login", json={"email": other, "password": "secret123"})
        assert r.status_code == 200 and r.json()["user"]["id"] == me["id"]
        assert (await phone.post("/auth/forgot-password", json={"email": other})).status_code == 204
        r = await phone.post("/auth/reset-password", json={"email": other, "code": code_for(other, "reset"), "password": "newpass123"})
        assert r.status_code == 200 and r.json()["user"]["id"] == me["id"]
    await confirm(client, other)  # the main account's email gets the codes for changes, not Google's
    assert SENT[-1][:2] == (other, "confirm")
    assert (await client.post("/auth/forgot-password", json={"email": other})).status_code == 204
    assert SENT[-1][:2] == (other, "confirm")  # a reset asked by anyone does not void the open code
    await client.post("/auth/register", json={**BODY, "email": other})
    assert SENT[-1][:2] == (other, "exists")  # one email, one account
    tokens["d" * 20] = GoogleIdentity(sub=uuid.uuid4().hex, email=other, name="Gia")
    async with browser() as tablet:  # a Google account with that email finds this account, which has its Google already
        r = await tablet.post("/auth/google", json={"id_token": "d" * 20})
        assert r.status_code == 409 and not await exists(other)


async def test_the_demo_account_adds_no_password() -> None:
    demo = UserAccount(uuid.uuid4(), "Demo", "demo@x", uuid.uuid4(), "owner", {}, False, None)  # type: ignore[arg-type]
    with pytest.raises(Forbidden):
        await use_cases.start_password(None, None, demo, "a@b.c", "secret123", "demo@x")  # type: ignore[arg-type]
