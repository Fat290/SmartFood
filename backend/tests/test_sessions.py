"""Staying signed in (refresh tokens) and the forgotten password, over HTTP against the dev database."""

import asyncio
import smtplib
import uuid
from collections.abc import AsyncIterator
from datetime import UTC, datetime, timedelta
from email.message import EmailMessage
from typing import Any, ClassVar, Self

import httpx
import pytest
from sqlalchemy import select, update

from app.core.config import settings
from app.core.db import SessionLocal
from app.core.deps import REFRESH_COOKIE, SESSION_COOKIE
from app.main import app
from app.modules.identity.application import use_cases
from app.modules.identity.domain.entities import GoogleIdentity
from app.modules.identity.infrastructure import mail
from app.modules.identity.infrastructure.models import AuthSession, PasswordReset, User
from app.modules.identity.infrastructure.repository import (
    SqlHouseholdRepository,
    SqlIdentityRepository,
    SqlUserRepository,
)
from app.modules.identity.infrastructure.sessions import SqlSessionRepository
from tests.accounts import SENT, code_for, delete_accounts, sign_up, unverify
from tests.test_security import client  # noqa: F401  # the shared HTTP fixture

BASE = "http://test/api/v1"


def browser(cookies: dict[str, str] | None = None) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url=BASE, cookies=cookies)


@pytest.fixture
async def email(client: httpx.AsyncClient) -> AsyncIterator[str]:  # noqa: F811
    """A throw-away account, signed in on `client`."""
    address = f"session-{uuid.uuid4().hex[:10]}@example.com"
    r = await sign_up(client, {"full_name": "Session", "email": address, "password": "secret123"})
    assert r.status_code == 200
    yield address
    await delete_accounts(address)


async def sessions_of(email: str) -> list[AuthSession]:
    async with SessionLocal() as s:
        return list(await s.scalars(select(AuthSession).join(User, User.id == AuthSession.user_id).where(User.email == email)))


async def age(email: str, **values: Any) -> None:
    async with SessionLocal() as s:
        await s.execute(update(AuthSession).where(AuthSession.user_id.in_(select(User.id).where(User.email == email))).values(**values))
        await s.commit()


async def renew(token: str) -> httpx.Response:
    async with browser({REFRESH_COOKIE: token}) as b:
        return await b.post("/auth/refresh")


async def test_refresh_swaps_the_token_and_keeps_only_its_hash(client: httpx.AsyncClient, email: str) -> None:  # noqa: F811
    old = client.cookies[REFRESH_COOKIE]
    client.cookies.delete(SESSION_COOKIE)
    r = await client.post("/auth/refresh")
    assert r.status_code == 204
    new = client.cookies[REFRESH_COOKIE]
    header = next(c for c in r.headers.get_list("set-cookie") if c.startswith(REFRESH_COOKIE)).lower()
    assert "httponly" in header and "samesite=lax" in header and "path=/api/v1/auth" in header and "max-age=2592000" in header
    assert new != old and (await client.get("/users/me")).json()["email"] == email
    (row,) = await sessions_of(email)
    assert new.split(".")[1] not in (row.token_hash, row.previous_hash)


async def test_a_used_token_ends_the_session_for_everyone(client: httpx.AsyncClient, email: str) -> None:  # noqa: F811
    stolen = client.cookies[REFRESH_COOKIE]
    assert (await client.post("/auth/refresh")).status_code == 204
    await age(email, rotated_at=datetime.now(UTC) - timedelta(minutes=1))
    assert (await renew(stolen)).status_code == 401
    assert (await client.post("/auth/refresh")).status_code == 401  # the good token too: nobody knows whose the copy is
    assert await sessions_of(email) == []


async def test_two_tabs_renewing_at_once_both_stay_signed_in(client: httpx.AsyncClient, email: str) -> None:  # noqa: F811
    token = client.cookies[REFRESH_COOKIE]
    answers = await asyncio.gather(*(renew(token) for _ in range(4)))
    assert [r.status_code for r in answers] == [204] * 4
    assert sum(REFRESH_COOKIE in r.cookies for r in answers) == 1 and all(SESSION_COOKIE in r.cookies for r in answers)


async def test_expired_missing_and_made_up_tokens_are_refused(client: httpx.AsyncClient, email: str) -> None:  # noqa: F811
    assert (await renew(f"{uuid.uuid4().hex}.x")).status_code == 401
    assert (await renew("nonsense")).status_code == 401
    async with browser() as b:
        assert (await b.post("/auth/refresh")).status_code == 401
        assert (await b.post("/auth/logout")).status_code == 204
    await age(email, expires_at=datetime.now(UTC) - timedelta(seconds=1))
    assert (await client.post("/auth/refresh")).status_code == 401


async def test_signing_out_kills_the_refresh_token(client: httpx.AsyncClient, email: str) -> None:  # noqa: F811
    token = client.cookies[REFRESH_COOKIE]
    async with browser() as phone:
        await phone.post("/auth/login", json={"email": email, "password": "secret123"})
        assert (await client.post("/auth/logout")).status_code == 204
        assert REFRESH_COOKIE not in client.cookies and SESSION_COOKIE not in client.cookies
        assert (await renew(token)).status_code == 401
        assert (await phone.post("/auth/refresh")).status_code == 204  # other devices stay signed in


async def google(email: str, sub: str | None = None) -> bool:
    async with SessionLocal() as s:

        async def no_storage(_: uuid.UUID) -> None: ...

        identity = GoogleIdentity(sub=sub or uuid.uuid4().hex, email=email, name="Owner")
        repos = SqlUserRepository(s), SqlHouseholdRepository(s), SqlIdentityRepository(s), SqlSessionRepository(s)
        return (await use_cases.google_login(*repos, no_storage, identity))[1]


async def test_google_taking_over_an_unverified_password_signs_out_its_devices(client: httpx.AsyncClient, email: str) -> None:  # noqa: F811
    await unverify(email)
    assert await google(email)
    assert (await client.post("/auth/refresh")).status_code == 401


async def test_google_joining_a_verified_password_keeps_its_devices(client: httpx.AsyncClient, email: str) -> None:  # noqa: F811
    assert not await google(email)
    assert (await client.post("/auth/refresh")).status_code == 204


async def reset(b: httpx.AsyncClient, email: str, code: str, password: str = "new-secret-1") -> httpx.Response:
    return await b.post("/auth/reset-password", json={"email": email, "code": code, "password": password})


async def test_reset_code_sets_a_new_password_once(client: httpx.AsyncClient, email: str, mails: list[tuple[str, str, str, str]]) -> None:  # noqa: F811
    async with browser() as b:
        r = await b.post("/auth/forgot-password", json={"email": email.upper()}, headers={"Accept-Language": "vi"})
        assert r.status_code == 204
        ((to, _, language, code),) = [m for m in mails if m[1] == "reset"]
        assert to == email and language == "vi" and len(code) == 6
        wrong = f"{(int(code) + 1) % 1_000_000:06d}"
        r = await reset(b, email, wrong)
        assert r.status_code == 422 and r.json()["code"] == "invalid_input"
        r = await reset(b, email, code)
        assert r.status_code == 200 and r.json()["user"]["email"] == email
        assert (await b.get("/users/me")).status_code == 200  # signed in with it
        assert (await reset(b, email, code)).status_code == 422  # used up
    assert (await client.post("/auth/refresh")).status_code == 401  # the old device is out
    async with browser() as b:
        assert (await b.post("/auth/login", json={"email": email, "password": "secret123"})).status_code == 401
        assert (await b.post("/auth/login", json={"email": email, "password": "new-secret-1"})).status_code == 200


async def test_reset_code_dies_after_five_wrong_tries_or_fifteen_minutes(
    client: httpx.AsyncClient, email: str, mails: list[tuple[str, str, str, str]]  # noqa: F811
) -> None:
    await client.post("/auth/forgot-password", json={"email": email})
    code = code_for(email, "reset")
    wrong = f"{(int(code) + 1) % 1_000_000:06d}"
    for _ in range(5):
        assert (await reset(client, email, wrong)).status_code == 422
    assert (await reset(client, email, code)).status_code == 422
    await client.post("/auth/forgot-password", json={"email": email})  # a new code starts over
    code = code_for(email, "reset")
    async with SessionLocal() as s:
        user_id = await s.scalar(select(User.id).where(User.email == email))
        await s.execute(update(PasswordReset).where(PasswordReset.user_id == user_id).values(expires_at=datetime.now(UTC)))
        await s.commit()
    assert (await reset(client, email, code)).status_code == 422
    assert (await client.post("/auth/login", json={"email": email, "password": "secret123"})).status_code == 200


async def test_forgot_password_never_tells_whether_an_email_has_an_account(client: httpx.AsyncClient, mails: list[tuple[str, str, str, str]]) -> None:  # noqa: F811
    unknown = f"nobody-{uuid.uuid4().hex[:8]}@example.com"
    for address in (unknown, settings.demo_user_email):  # the shared demo account keeps its password
        assert (await client.post("/auth/forgot-password", json={"email": address})).status_code == 204
    assert mails == []
    assert (await reset(client, unknown, "123456")).json()["detail"] == "Wrong or expired code"
    codes = [(await client.post("/auth/forgot-password", json={"email": unknown})).status_code for _ in range(5)]
    assert codes == [204, 204, 204, 204, 429]


async def test_a_stranger_asking_for_resets_voids_no_other_code(client: httpx.AsyncClient) -> None:  # noqa: F811
    """Forgot-password takes any email: it neither replaces a Settings code still open nor uses up its mails."""
    email = f"r-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await sign_up(client, {"full_name": "Re", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        assert (await client.post("/auth/confirm-code", headers=auth)).status_code == 202
        confirm = code_for(email, "confirm")
        for _ in range(5):  # a stranger, as often as the reset limit lets them
            assert (await client.post("/auth/forgot-password", json={"email": email})).status_code == 204
        assert not any(to == email and kind == "reset" for to, kind, _, _ in SENT)
        assert (await client.post("/auth/confirm-code", headers=auth)).status_code == 202  # its own mails are left
        confirm = code_for(email, "confirm")
        r = await client.post("/auth/change-password", headers=auth, json={"code": confirm, "new_password": "new-secret-1"})
        assert r.status_code == 204
    finally:
        await delete_accounts(email)


class FakeSmtp:
    sent: ClassVar[list[EmailMessage]] = []
    steps: ClassVar[list[str]] = []

    def __init__(self, host: str, port: int, timeout: float) -> None:
        self.steps.append(f"{host}:{port}")

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_: object) -> None: ...

    def starttls(self, context: object) -> None:
        self.steps.append("tls")

    def login(self, user: str, password: str) -> None:
        self.steps.append("login")

    def send_message(self, message: EmailMessage) -> None:
        self.sent.append(message)


async def test_mail_goes_out_over_tls_or_to_the_log_outside_production(
    client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture  # noqa: F811
) -> None:
    monkeypatch.setattr(smtplib, "SMTP", FakeSmtp)
    monkeypatch.setattr(settings, "smtp_user", None)
    mail.send("a@example.com", "reset", "en", "012345")
    assert "012345" in caplog.text and not FakeSmtp.sent

    monkeypatch.setattr(settings, "env", "production")
    assert (await client.get("/auth/options")).json() == {"password_reset": False}
    caplog.clear()
    mail.send("a@example.com", "reset", "en", "012345")
    assert caplog.text == ""  # a live code never reaches a production log

    monkeypatch.setattr(settings, "smtp_user", "app@example.com")
    monkeypatch.setattr(settings, "smtp_password", "pw")
    assert (await client.get("/auth/options")).json() == {"password_reset": True}
    mail.send("a@example.com", "reset", "vi", "012345")
    (message,) = FakeSmtp.sent
    assert FakeSmtp.steps == [f"{settings.smtp_host}:{settings.smtp_port}", "tls", "login"]
    assert message["To"] == "a@example.com" and "012345" in message["Subject"]
    text, page = message.get_body(("plain",)), message.get_body(("html",))
    assert text and page and "15 phút" in text.get_content() and "012345" in text.get_content()
    assert "012345" in page.get_content() and 'lang="vi"' in page.get_content()
    (logo,) = [p for p in message.walk() if p.get_content_type() == "image/png"]
    assert logo["Content-ID"] == "<sfg-logo@smartfoodguardian>" and "cid:sfg-logo@smartfoodguardian" in page.get_content()  # the icon travels inside


def test_a_mail_without_a_code_shows_no_code_box_and_escapes_its_words() -> None:
    page = mail.message("a@example.com", "exists", "en").get_body(("html",))
    assert page
    html = page.get_content()
    assert "#E4F35C" not in html and "&quot;Forgot password?&quot;" in html
