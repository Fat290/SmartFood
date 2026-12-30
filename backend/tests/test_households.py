"""UC10 households, Google sign-in and the UC14 consent flag, over HTTP against the dev database."""

import uuid

import httpx
import pytest

from app.core import events
from app.modules.identity.domain.entities import GoogleIdentity
from app.modules.identity.infrastructure import google
from app.modules.identity.interfaces import router as identity_router
from tests.accounts import SENT, delete_accounts, sign_up, unverify
from tests.test_api_flow import client  # noqa: F401  # the shared HTTP fixture


async def _account(http: httpx.AsyncClient, email: str, name: str) -> dict[str, str]:
    r = await sign_up(http, {"full_name": name, "email": email, "password": "secret123"})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


async def _add(http: httpx.AsyncClient, auth: dict[str, str], name: str, section: str = "Freezer") -> None:
    sections = {s["name"]: s["id"] for loc in (await http.get("/storage/locations", headers=auth)).json() for s in loc["sections"]}
    body = {"storage_section_id": sections[section], "quantity": 1, "custom_name": name, "unit": "pcs"}
    assert (await http.post("/inventory/entries", headers=auth, json=body)).status_code == 201


async def _names(http: httpx.AsyncClient, auth: dict[str, str]) -> set[str]:
    return {e["name"] for e in (await http.get("/inventory/entries", headers=auth)).json()}


async def test_join_share_and_remove(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    tag = uuid.uuid4().hex[:8]
    a_email, b_email = f"a-{tag}@example.com", f"b-{tag}@example.com"
    try:
        a, b = await _account(client, a_email, "Anna"), await _account(client, b_email, "Binh")
        await _add(client, a, "Soup")
        await _add(client, b, "Dumplings")
        assert (await client.post("/shopping/items", headers=b, json={"name": "Rice"})).status_code == 201
        home =(await client.get("/households/me", headers=a)).json()
        assert home["name"] == "Anna's kitchen" and [m["role"] for m in home["members"]] == ["owner"]

        # Join with a sloppy code: B was alone, so B's stock moves into the same zone of A's kitchen
        code = home["invite_code"]
        r = await client.post("/households/join", headers=b, json={"code": f"{code[:3].lower()}-{code[3:]}"})
        assert r.status_code == 200, r.text
        assert [(m["full_name"], m["role"]) for m in r.json()["members"]] == [("Anna", "owner"), ("Binh", "member")]
        assert await _names(client, a) == await _names(client, b) == {"Soup", "Dumplings"}
        shared = (await client.get("/inventory/entries", headers=a)).json()
        dumplings = next(e for e in shared if e["name"] == "Dumplings")
        assert dumplings["zone"] == "Freezer"
        assert {e["name"]: e["added_by"] for e in shared} == {"Soup": "Anna", "Dumplings": "Binh"}  # whose each food is
        # A uses some of B's dumplings: the history says who did what
        await client.post(f"/inventory/entries/{dumplings['id']}/consume", headers=a, json={"quantity_used": 0.5})
        hist = (await client.get(f"/inventory/entries/{dumplings['id']}/history", headers=b)).json()
        assert [(h["kind"], h["by"]) for h in hist if h["kind"] == "used"] == [("used", "Anna")]
        # B's shopping list comes along instead of being deleted with B's old household
        assert [i["name"] for i in (await client.get("/shopping/items", headers=a)).json()] == ["Rice"]
        assert (await client.post("/households/join", headers=b, json={"code": code})).status_code == 409

        # Joined once, stay put: a member leaves first, an owner with members cannot join or leave
        c_email = f"c-{tag}@example.com"
        c = await _account(client, c_email, "Chi")
        c_code = (await client.get("/households/me", headers=c)).json()["invite_code"]
        r = await client.post("/households/join", headers=b, json={"code": c_code})
        assert r.status_code == 409 and "Leave" in r.json()["detail"]
        r = await client.post("/households/join", headers=a, json={"code": c_code})
        assert r.status_code == 409 and "members" in r.json()["detail"]
        assert (await client.post("/households/me/leave", headers=a)).status_code == 409

        # Owner-only actions
        assert (await client.patch("/households/me", headers=b, json={"name": "Mine"})).status_code == 403
        assert (await client.patch("/households/me", headers=a, json={"name": "Home"})).json()["name"] == "Home"
        new_code = (await client.post("/households/me/invite-code", headers=a)).json()["invite_code"]
        assert new_code != code
        assert (await client.post("/households/join", headers=a, json={"code": code})).status_code == 404

        # B's live feed of the kitchen, open while the owner removes B: it ends at its next check
        monkeypatch.setattr(events, "PING_SECONDS", 0.01)
        b_id = (await client.get("/users/me", headers=b)).json()["id"]
        feed = (await identity_router.household_events(uuid.UUID(home["id"]), uuid.UUID(b_id))).body_iterator
        assert [await anext(feed), await anext(feed)] == [": connected\n\n", ": ping\n\n"]  # type: ignore[call-overload]

        # The owner removes B: B gets an empty kitchen of their own, the shared stock stays
        r = await client.delete(f"/households/me/members/{b_id}", headers=a)
        with pytest.raises(StopAsyncIteration):
            await anext(feed)  # type: ignore[call-overload]
        assert [m["full_name"] for m in r.json()["members"]] == ["Anna"]
        assert await _names(client, b) == set() and await _names(client, a) == {"Soup", "Dumplings"}
        assert (await client.get("/households/me", headers=b)).json()["members"][0]["role"] == "owner"
        assert (await client.post("/households/me/leave", headers=a)).status_code == 422  # alone: nothing to leave

        # UC14 consent
        assert (await client.get("/users/me", headers=a)).json()["consent_store_crops"] is False
        r = await client.patch("/users/me", headers=a, json={"consent_store_crops": True, "full_name": "Anna K"})
        assert r.json()["consent_store_crops"] is True and r.json()["full_name"] == "Anna K"
    finally:
        await delete_accounts(a_email, b_email, f"c-{tag}@example.com")


async def test_google_sign_in(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    tag = uuid.uuid4().hex[:8]
    known, legacy, fresh = f"g-{tag}@example.com", f"old-{tag}@example.com", f"new-{tag}@example.com"
    who: dict[str, GoogleIdentity] = {}
    monkeypatch.setattr(google, "verify_token", lambda token: who[token])
    try:
        await _account(client, known, "Chi")
        who["t1" * 10] = GoogleIdentity(sub=f"sub-{tag}", email=known, name="Chi G")
        r = await client.post("/auth/google", json={"id_token": "t1" * 10})
        assert r.status_code == 200, r.text
        user = r.json()["user"]
        assert user["google_linked"] and user["has_password"] and user["full_name"] == "Chi"
        assert [m["provider"] for m in user["methods"]] == ["password", "google"]
        # A password proved by its mailed code stays, and so do its devices
        assert (await client.post("/auth/login", json={"email": known, "password": "secret123"})).status_code == 200

        # A password from before codes were mailed: whoever set it first may not own the mailbox, so it goes
        await _account(client, legacy, "Bao")
        await unverify(legacy)
        who["t4" * 10] = GoogleIdentity(sub=f"sub4-{tag}", email=legacy, name="Bao G")
        r = await client.post("/auth/google", json={"id_token": "t4" * 10}, headers={"Accept-Language": "vi"})
        assert r.json()["user"]["google_linked"] and not r.json()["user"]["has_password"]
        assert SENT[-1] == (legacy, "unlinked", "vi", "")
        assert (await client.post("/auth/login", json={"email": legacy, "password": "secret123"})).status_code == 401

        who["t2" * 10] = GoogleIdentity(sub=f"sub2-{tag}", email=fresh, name="Dung")
        r = await client.post("/auth/google", json={"id_token": "t2" * 10})
        user = r.json()["user"]
        assert user["email"] == fresh and not user["has_password"] and user["household_role"] == "owner"
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        assert len((await client.get("/storage/locations", headers=auth)).json()) == 2  # default fridge and pantry
        # A Google-only account has no password to guess
        assert (await client.post("/auth/login", json={"email": fresh, "password": "anything1"})).status_code == 401

        # Same email, different Google account: refused rather than taken over
        who["t3" * 10] = GoogleIdentity(sub=f"other-{tag}", email=known, name="X")
        assert (await client.post("/auth/google", json={"id_token": "t3" * 10})).status_code == 409
    finally:
        await delete_accounts(known, legacy, fresh)


async def test_register_is_limited_per_client_ip(client: httpx.AsyncClient) -> None:  # noqa: F811
    from app.modules.identity.interfaces import router

    tag = uuid.uuid4().hex[:8]
    saved = router.REGISTRATIONS.max_hits, router.REGISTRATIONS._hits
    router.REGISTRATIONS.max_hits, router.REGISTRATIONS._hits = 1, {}
    try:
        await _account(client, f"r1-{tag}@example.com", "Ray")
        r = await client.post("/auth/register", json={"full_name": "Ray", "email": f"r2-{tag}@example.com", "password": "secret123"})
        assert r.status_code == 429 and r.json()["code"] == "rate_limited"
    finally:
        router.REGISTRATIONS.max_hits, router.REGISTRATIONS._hits = saved
        await delete_accounts(f"r1-{tag}@example.com", f"r2-{tag}@example.com")
