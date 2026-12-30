"""The user profile (2026-12-13): picture, password, devices, body data with its kcal suggestion, used-up rate."""

import io
import uuid
from collections.abc import AsyncIterator
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import httpx
import pytest
from PIL import Image

from app.core.config import settings
from app.core.db import SessionLocal
from app.core.deps import REFRESH_COOKIE
from app.core.security import create_access_token
from app.modules.identity.domain.body import BodyProfile, suggest_kcal
from app.modules.identity.domain.sessions import Device
from app.modules.identity.infrastructure.account_data import SqlAccountData
from app.modules.identity.interfaces import router
from app.modules.recognition.infrastructure.storage import (
    CloudinaryImageStorage,
    LocalImageStorage,
)
from tests.accounts import confirm, delete_accounts
from tests.test_api_flow import client  # noqa: F401  # the shared HTTP fixture
from tests.test_delete_account import _id
from tests.test_households import _account, _add
from tests.test_sessions import browser
from tests.test_vision import jpeg_with_gps

WINDOWS = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1"


@pytest.mark.parametrize(
    ("agent", "name"),
    [
        (WINDOWS, ("Chrome", "Windows")),
        (WINDOWS + " Edg/131.0.0.0", ("Edge", "Windows")),
        (WINDOWS.replace("AppleWebKit", "coc_coc_browser/131 AppleWebKit"), ("Cốc Cốc", "Windows")),
        (IPHONE, ("Safari", "iPhone")),
        (IPHONE.replace("Version/18.1", "CriOS/131"), ("Chrome", "iPhone")),
        ("Mozilla/5.0 (X11; Linux x86_64; rv:133.0) Gecko/20100101 Firefox/133.0", ("Firefox", "Linux")),
        ("curl/8", (None, None)),
        (None, (None, None)),
    ],
)
def test_a_device_is_named_from_its_user_agent(agent: str | None, name: tuple[str | None, str | None]) -> None:
    now = datetime.now(UTC)
    device = Device(uuid.uuid4(), agent, now, now)
    assert (device.browser, device.system) == name


def body(**changes: Any) -> BodyProfile:
    return BodyProfile(**{"height_cm": 170, "weight_kg": 65.0, "birth_year": 2000, "sex": "male", "activity": "light", **changes})


def test_kcal_suggestion_follows_mifflin_st_jeor() -> None:
    # 10*65 + 6.25*170 - 5*26 + 5 = 1587.5; x 1.375 = 2182.8, to the nearest 50
    kcal = suggest_kcal(body(), 2026)
    assert kcal and (kcal.lose, kcal.keep, kcal.gain) == (1900, 2200, 2500)
    woman = suggest_kcal(body(sex="female"), 2026)  # 1421.5 x 1.375 = 1954.6
    assert woman and (woman.lose, woman.keep, woman.gain) == (1650, 1950, 2250)


def test_kcal_suggestion_stays_safe() -> None:
    small = suggest_kcal(body(sex="female", height_cm=150, weight_kg=45, birth_year=1950, activity="sedentary"), 2026)
    assert small and (small.lose, small.keep, small.gain) == (1200, 1200, 1300)  # never under the floor
    thin = suggest_kcal(body(weight_kg=50), 2026)  # BMI 17.3
    assert thin and thin.lose is None and thin.gain == thin.keep + 300
    heavy = suggest_kcal(body(height_cm=250, weight_kg=300, activity="very_active"), 2026)
    assert heavy and heavy.gain == 6000  # what the target accepts
    assert suggest_kcal(body(birth_year=2008), 2026) is None  # turns 18 this year, maybe not yet
    assert suggest_kcal(body(birth_year=2007), 2026) is not None
    for missing in ("height_cm", "weight_kg", "birth_year", "sex", "activity"):
        assert suggest_kcal(body(**{missing: None}), 2026) is None


@pytest.fixture
async def me(client: httpx.AsyncClient) -> AsyncIterator[tuple[str, dict[str, str]]]:  # noqa: F811
    """A throw-away account signed in on `client`: its email and Bearer header."""
    email = f"profile-{uuid.uuid4().hex[:8]}@example.com"
    yield email, await _account(client, email, "Pro File")
    await delete_accounts(email)


async def test_body_data_is_kept_for_its_owner_alone(client: httpx.AsyncClient, me: tuple[str, dict[str, str]]) -> None:  # noqa: F811
    _, auth = me
    empty = {"height_cm": None, "weight_kg": None, "birth_year": None, "sex": None, "activity": None, "kcal": None}
    assert (await client.get("/users/me/body", headers=auth)).json() == empty
    figures = {"height_cm": 170, "weight_kg": 65.5, "birth_year": 1990, "sex": "female", "activity": "moderate"}
    r = await client.put("/users/me/body", headers=auth, json=figures)
    assert r.status_code == 200 and r.json()["kcal"]["keep"] > r.json()["kcal"]["lose"] > 1200
    assert (await client.get("/users/me/body", headers=auth)).json() == r.json()
    # Nothing that reaches a kitchen member or a prompt carries it
    for path in ("/users/me", "/users/me/kitchen-profile", "/households/me"):
        text = (await client.get(path, headers=auth)).text
        assert not any(word in text for word in ("height", "weight", "birth", "65.5", "1990"))

    r = await client.put("/users/me/body", headers=auth, json={"height_cm": 170})  # what is left out is forgotten
    assert r.json() == {**empty, "height_cm": 170}
    assert (await client.put("/users/me/body", headers=auth, json={})).json() == empty
    for wrong in ({"height_cm": 17}, {"weight_kg": 900}, {"birth_year": date.today().year + 1}, {"sex": "x"}, {"bmi": 20}):
        assert (await client.put("/users/me/body", headers=auth, json=wrong)).status_code == 422, wrong


async def test_a_new_account_is_asked_its_profile_once(client: httpx.AsyncClient, me: tuple[str, dict[str, str]]) -> None:  # noqa: F811
    _, auth = me
    assert (await client.get("/users/me", headers=auth)).json()["onboarded"] is False
    assert (await client.patch("/users/me", headers=auth, json={"onboarded": True})).json()["onboarded"] is True
    assert (await client.get("/users/me", headers=auth)).json()["onboarded"] is True


async def test_the_kcal_preview_stores_nothing(client: httpx.AsyncClient, me: tuple[str, dict[str, str]]) -> None:  # noqa: F811
    _, auth = me
    figures = {"height_cm": 170, "weight_kg": 65, "birth_year": 1990, "sex": "male", "activity": "light"}
    r = await client.post("/users/me/body/kcal", headers=auth, json=figures)
    assert r.status_code == 200 and r.json()["lose"] < r.json()["keep"] < r.json()["gain"]
    assert (await client.get("/users/me/body", headers=auth)).json()["height_cm"] is None
    assert (await client.post("/users/me/body/kcal", headers=auth, json={"height_cm": 170})).json() is None
    young = {**figures, "birth_year": date.today().year - 16}
    assert (await client.post("/users/me/body/kcal", headers=auth, json=young)).json() is None


async def test_avatar_is_a_small_square_without_metadata(
    client: httpx.AsyncClient, me: tuple[str, dict[str, str]], monkeypatch: pytest.MonkeyPatch, tmp_path: Path  # noqa: F811
) -> None:
    email, auth = me
    monkeypatch.setattr(router, "get_storage", lambda: LocalImageStorage(str(tmp_path), "http://test"))
    files = {"file": ("me.jpg", jpeg_with_gps(), "image/jpeg")}
    r = await client.post("/users/me/avatar", headers=auth, files=files)
    first = r.json()["avatar_url"]
    assert r.status_code == 200 and first.startswith("http://test/media/avatars/")
    with Image.open(io.BytesIO((tmp_path / "avatars" / first.rsplit("/", 1)[1]).read_bytes())) as img:
        assert img.size == (256, 256) and not img.getexif()
    assert (await client.get("/households/me", headers=auth)).json()["members"][0]["avatar_url"] == first

    second = (await client.post("/users/me/avatar", headers=auth, files=files)).json()["avatar_url"]
    assert second != first and [f"http://test/media/avatars/{f.name}" for f in (tmp_path / "avatars").iterdir()] == [second]
    async with SessionLocal() as s:
        assert await SqlAccountData(s).photos(await _id(email)) == [second]  # deleted with the account

    assert (await client.post("/users/me/avatar", headers=auth, files={"file": ("x.jpg", b"no photo", "image/jpeg")})).status_code == 422
    monkeypatch.setattr(settings, "scan_max_bytes", 10)
    assert (await client.post("/users/me/avatar", headers=auth, files={"file": ("x.jpg", b"x" * 11, "image/jpeg")})).status_code == 413
    assert (await client.delete("/users/me/avatar", headers=auth)).status_code == 204
    assert (await client.get("/users/me", headers=auth)).json()["avatar_url"] is None
    assert list((tmp_path / "avatars").iterdir()) == []


async def test_devices_are_listed_and_signed_out_one_by_one(client: httpx.AsyncClient, me: tuple[str, dict[str, str]]) -> None:  # noqa: F811
    email, _ = me
    async with browser() as phone, browser() as stranger:
        phone.headers["user-agent"] = IPHONE
        assert (await phone.post("/auth/login", json={"email": email, "password": "secret123"})).status_code == 200
        devices = (await client.get("/auth/sessions")).json()
        assert [(d["system"], d["current"]) for d in devices] == [("iPhone", False), (None, True)]

        other = f"profile-{uuid.uuid4().hex[:8]}@example.com"
        try:
            await _account(stranger, other, "Someone Else")
            assert (await stranger.delete(f"/auth/sessions/{devices[0]['id']}")).status_code == 404  # not theirs
        finally:
            await delete_accounts(other)
        assert (await client.delete(f"/auth/sessions/{devices[0]['id']}")).status_code == 204
        assert (await phone.post("/auth/refresh")).status_code == 401
    assert [d["current"] for d in (await client.get("/auth/sessions")).json()] == [True]
    client.headers["user-agent"] = WINDOWS  # a session opened before the names existed gets one when it renews
    assert (await client.post("/auth/refresh")).status_code == 204
    assert (await client.get("/auth/sessions")).json()[0]["browser"] == "Chrome"


async def test_changing_the_password_signs_the_other_devices_out(client: httpx.AsyncClient, me: tuple[str, dict[str, str]]) -> None:  # noqa: F811
    email, _ = me
    async with browser() as phone:
        await phone.post("/auth/login", json={"email": email, "password": "secret123"})
        r = await client.post("/auth/change-password", json={"code": "000000", "new_password": "new-secret-1"})
        assert r.status_code == 422 and r.json()["code"] == "invalid_input"  # no code mailed yet
        code = await confirm(client, email)  # the old password is not needed: the main email is the proof
        assert (await client.post("/auth/change-password", json={"code": code, "new_password": "short"})).status_code == 422
        assert (await phone.post("/auth/refresh")).status_code == 204  # nothing happened yet
        r = await client.post("/auth/change-password", json={"code": code, "new_password": "new-secret-1"})
        assert r.status_code == 204
        assert (await phone.post("/auth/refresh")).status_code == 401
        assert (await client.post("/auth/refresh")).status_code == 204
        assert (await phone.post("/auth/login", json={"email": email, "password": "secret123"})).status_code == 401
        assert (await phone.post("/auth/login", json={"email": email, "password": "new-secret-1"})).status_code == 200
    # An API client has no session to keep: everyone goes
    auth = {"Authorization": f"Bearer {create_access_token(await _id(email))}"}
    async with browser() as api:
        code = await confirm(api, email, auth)
        r = await api.post("/auth/change-password", headers=auth, json={"code": code, "new_password": "new-secret-2"})
        assert r.status_code == 204
    assert (await client.post("/auth/refresh")).status_code == 401


async def test_the_shared_demo_account_keeps_its_password_and_devices(client: httpx.AsyncClient) -> None:  # noqa: F811
    auth = {"Authorization": f"Bearer {create_access_token(await _id(settings.demo_user_email))}"}
    client.cookies.delete(REFRESH_COOKIE)
    assert (await client.get("/auth/sessions", headers=auth)).json() == []  # not the other visitors
    assert (await client.delete(f"/auth/sessions/{uuid.uuid4()}", headers=auth)).status_code == 403
    r = await client.post("/auth/change-password", headers=auth, json={"code": "123456", "new_password": "new-secret-1"})
    assert r.status_code == 403
    assert (await client.post("/auth/confirm-code", headers=auth)).status_code == 403
    # Nor who is in its kitchen, its invite code, or the name and picture the other visitors see
    assert (await client.patch("/households/me", headers=auth, json={"name": "Mine"})).status_code == 403
    assert (await client.post("/households/me/invite-code", headers=auth)).status_code == 403
    assert (await client.post("/households/me/leave", headers=auth)).status_code == 403
    assert (await client.delete(f"/households/me/members/{uuid.uuid4()}", headers=auth)).status_code == 403
    assert (await client.patch("/users/me", headers=auth, json={"full_name": "Someone"})).status_code == 403
    assert (await client.delete("/users/me/avatar", headers=auth)).status_code == 403
    photo = {"file": ("a.jpg", b"not read", "image/jpeg")}
    assert (await client.post("/users/me/avatar", headers=auth, files=photo)).status_code == 403
    assert (await client.patch("/users/me", headers=auth, json={"reminder_hour": 8})).status_code == 200  # its settings still work


async def test_used_up_rate_counts_how_each_food_ended(client: httpx.AsyncClient, me: tuple[str, dict[str, str]]) -> None:  # noqa: F811
    _, auth = me
    for name in ("Soup", "Rice", "Milk", "Tofu"):
        await _add(client, auth, name)
    ids = {e["name"]: e["id"] for e in (await client.get("/inventory/entries", headers=auth)).json()}

    async def end(name: str, how: str, quantity: float) -> None:
        r = await client.post(f"/inventory/entries/{ids[name]}/{how}", headers=auth, json={"quantity_used": quantity})
        assert r.status_code == 200, r.text

    await end("Soup", "consume", 0.5)
    await end("Soup", "consume", 0.5)  # two helpings, one food
    await end("Rice", "consume", 0.5)
    await end("Rice", "discard", 0.5)  # half eaten, then thrown away
    await end("Milk", "consume", 0.5)  # not finished: not counted
    assert (await client.get("/users/me/stats", headers=auth)).json() == {"used_up": 1, "thrown_away": 1}


async def test_a_deleted_photo_leaves_the_delivery_cache_too(monkeypatch: pytest.MonkeyPatch) -> None:
    gone: list[tuple[str, dict[str, Any]]] = []
    monkeypatch.setattr("cloudinary.uploader.destroy", lambda public_id, **options: gone.append((public_id, options)))
    monkeypatch.setattr("cloudinary.config", lambda **_: None)  # the real account's settings stay as they are
    storage = CloudinaryImageStorage("cloudinary://key:secret@cloud")
    await storage.delete("https://res.cloudinary.com/cloud/image/upload/v1/sfg/avatars/a1.jpg")
    await storage.delete("https://lh3.googleusercontent.com/a/b.jpg")  # not ours
    assert gone == [("sfg/avatars/a1", {"resource_type": "image", "invalidate": True})]
