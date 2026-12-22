"""Deleting an account (user decisions 2026-12-11), over HTTP against the dev database."""

import uuid
from datetime import date

import httpx
import pytest
from sqlalchemy import select

from app.core.config import settings
from app.core.db import SessionLocal
from app.core.security import create_access_token
from app.modules.advisory.infrastructure.models import MealLog
from app.modules.identity.infrastructure.models import Household, User
from app.modules.identity.interfaces import router
from app.modules.recognition.infrastructure.models import AIDetection, AIScan
from tests.accounts import confirm, delete_accounts
from tests.test_api_flow import client  # noqa: F401  # the shared HTTP fixture
from tests.test_households import _account, _add, _names


@pytest.fixture
def dropped(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The photos the endpoint deletes; the first one fails, as a photo store sometimes does."""
    urls: list[str] = []

    class Store:
        async def delete(self, url: str) -> None:
            urls.append(url)
            if len(urls) == 1:
                raise RuntimeError("store is down")

    monkeypatch.setattr(router, "get_storage", Store)
    return urls


async def _delete(http: httpx.AsyncClient, auth: dict[str, str], email: str, code: str | None = None) -> httpx.Response:
    """Delete with the code mailed to the account's main email, asked for here unless one is given."""
    return await http.post("/users/me/delete", headers=auth, json={"code": code or await confirm(http, email, auth)})


async def _id(email: str) -> uuid.UUID:
    async with SessionLocal() as s:
        user = await s.scalar(select(User.id).where(User.email == email))
        assert user
        return user


async def test_alone_everything_goes(client: httpx.AsyncClient, dropped: list[str]) -> None:  # noqa: F811
    email = f"solo-{uuid.uuid4().hex[:8]}@example.com"
    try:
        auth = await _account(client, email, "Solo")
        await _add(client, auth, "Soup")
        me = await _id(email)
        home = uuid.UUID((await client.get("/households/me", headers=auth)).json()["id"])
        async with SessionLocal() as s:
            scan = AIScan(user_id=me, image_url="scan.jpg", scan_status="done")
            s.add(scan)
            await s.flush()
            s.add(AIDetection(scan_id=scan.id, crop_image_url="crop.jpg", bbox_x=0, bbox_y=0, bbox_width=1, bbox_height=1, detection_confidence=1))
            s.add(MealLog(user_id=me, eaten_on=date.today(), dish_name="Pho", ingredients=[], totals={}, photo_url="meal.jpg"))
            await s.commit()

        assert (await _delete(client, auth, email, "000000")).status_code == 422  # no code mailed yet
        assert dropped == []
        r = await _delete(client, auth, email)
        assert r.status_code == 204, r.text
        assert "sfg_session=" in r.headers["set-cookie"]  # the browser is signed out
        assert dropped == ["crop.jpg", "meal.jpg", "scan.jpg"]  # one failure does not keep the rest
        async with SessionLocal() as s:
            assert await s.get(User, me) is None and await s.get(Household, home) is None
        assert (await client.get("/users/me", headers=auth)).status_code == 401  # the old token is worth nothing
        await _account(client, email, "Solo again")  # the email is free
    finally:
        await delete_accounts(email)


async def test_shared_kitchen_keeps_its_food(client: httpx.AsyncClient, dropped: list[str]) -> None:  # noqa: F811
    tag = uuid.uuid4().hex[:8]
    emails = [f"{n}-{tag}@example.com" for n in ("owner", "second", "third")]
    try:
        a, b, c = [await _account(client, e, n) for e, n in zip(emails, ("Anna", "Binh", "Chi"), strict=True)]
        code = (await client.get("/households/me", headers=a)).json()["invite_code"]
        for auth in (b, c):
            assert (await client.post("/households/join", headers=auth, json={"code": code})).status_code == 200
        await _add(client, a, "Soup")
        await _add(client, c, "Dumplings")
        soup = next(e for e in (await client.get("/inventory/entries", headers=b)).json() if e["name"] == "Soup")
        await client.post(f"/inventory/entries/{soup['id']}/consume", headers=a, json={"quantity_used": 0.5})

        # Chi left the kitchen earlier; her dumplings stayed and must not go with her account
        assert (await client.post("/households/me/leave", headers=c)).status_code == 200
        assert (await _delete(client, c, emails[2])).status_code == 204
        assert await _names(client, a) == {"Soup", "Dumplings"}

        # The owner goes: Binh, there the longest, takes over the kitchen and its food
        assert (await _delete(client, a, emails[0])).status_code == 204
        home = (await client.get("/households/me", headers=b)).json()
        assert [(m["full_name"], m["role"]) for m in home["members"]] == [("Binh", "owner")]
        left = (await client.get("/inventory/entries", headers=b)).json()
        assert {e["name"]: e["added_by"] for e in left} == {"Soup": "Binh", "Dumplings": "Binh"}
        history = (await client.get(f"/inventory/entries/{soup['id']}/history", headers=b)).json()
        assert [h["by"] for h in history if h["kind"] == "used"] == ["Binh"]  # the kitchen's report does not change
    finally:
        await delete_accounts(*emails)


async def test_the_shared_demo_account_cannot_be_deleted(client: httpx.AsyncClient) -> None:  # noqa: F811
    async with SessionLocal() as s:
        demo = await s.scalar(select(User.id).where(User.email == settings.demo_user_email))
    if demo is None:
        pytest.skip("no demo account in this database")
    r = await _delete(client, {"Authorization": f"Bearer {create_access_token(demo)}"}, settings.demo_user_email, "123456")
    assert r.status_code == 403
