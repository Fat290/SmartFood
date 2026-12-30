"""Overload and input guards: body size limit (413), per-IP rate limits (429), readable 422s, the unit whitelist,
paging, and the photo resize."""

import io
import typing
import uuid
from collections.abc import AsyncIterator

import httpx
import pytest
from PIL import Image
from starlette.applications import Starlette
from starlette.responses import PlainTextResponse
from starlette.routing import Route

from app.core import rate_limit
from app.core.body_limit import DEFAULT_MAX, MULTIPART_SLACK, max_body
from app.core.config import settings
from app.core.exceptions import TooManyRequests
from app.core.messages_vi import translate
from app.main import app
from app.modules.identity.interfaces import router as identity_router
from app.modules.inventory.domain.entities import Unit
from app.modules.inventory.infrastructure.models import UNITS
from app.modules.recognition.infrastructure.images import MAX_SIDE, clean_image
from tests.accounts import delete_accounts, sign_up
from tests.test_api_flow import client  # noqa: F401  # the shared HTTP fixture


class AnyId(dict[str, str]):
    def __missing__(self, key: str) -> str:
        return str(uuid.uuid4())


def test_unit_whitelist_matches_the_database_check() -> None:
    assert typing.get_args(Unit) == UNITS


def test_photos_are_resized_to_1920() -> None:
    buf = io.BytesIO()
    Image.new("RGB", (4000, 3000), "white").save(buf, format="PNG")
    image, mime = clean_image(buf.getvalue())
    with Image.open(io.BytesIO(image)) as out:
        assert max(out.size) == MAX_SIDE == 1920 and mime == "image/jpeg"


def test_rate_limit_buckets() -> None:
    assert rate_limit.bucket("POST", "/api/v1/auth/login") == "auth"
    assert rate_limit.bucket("POST", "/api/v1/auth/forgot-password") == "reset"
    assert rate_limit.bucket("POST", "/api/v1/auth/refresh") == "default"  # every open app renews every 15 minutes
    assert rate_limit.bucket("POST", "/api/v1/vision/scans") == "heavy"
    assert rate_limit.bucket("POST", "/api/v1/vision/freshness") == "default"  # no daily quota, runs on our CPU (2026-12-15)
    assert rate_limit.bucket("POST", f"/api/v1/assistant/conversations/{uuid.uuid4()}/messages") == "heavy"
    assert rate_limit.bucket("POST", "/api/v1/cook/picks") == rate_limit.bucket("POST", "/api/v1/shopping/ideas") == "heavy"
    assert rate_limit.bucket("POST", "/api/v1/recipes/suggest") == "default"  # code only since the library
    assert rate_limit.bucket("GET", "/api/v1/vision/scans") == "default"  # polling a scan is not an AI call
    assert rate_limit.bucket("GET", "/api/v1/health") is None
    assert rate_limit.bucket("OPTIONS", "/api/v1/auth/login") is None


async def test_rate_limit_answers_429_per_ip() -> None:
    async def ok(_: object) -> PlainTextResponse:
        return PlainTextResponse("ok")

    guarded = rate_limit.RateLimitMiddleware(Starlette(routes=[Route("/api/v1/auth/login", ok, methods=["POST"])]))
    guarded.limits["auth"].max_hits = 2
    transport = httpx.ASGITransport(app=guarded, client=("10.0.0.1", 1))
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as http:
        codes = [(await http.post("/api/v1/auth/login")).status_code for _ in range(3)]
        assert codes == [200, 200, 429]
        r = await http.post("/api/v1/auth/login")
        assert r.headers["retry-after"] == "60" and r.json()["code"] == "rate_limited"
        r = await http.post("/api/v1/auth/login", headers={"accept-language": "vi-VN,vi;q=0.9"})
        assert r.json()["detail"] == "Đăng nhập quá nhiều lần, đợi một phút nhé"
    other = httpx.ASGITransport(app=guarded, client=("10.0.0.2", 1))  # another address has its own window
    async with httpx.AsyncClient(transport=other, base_url="http://test") as http:
        assert (await http.post("/api/v1/auth/login")).status_code == 200


async def test_oversized_bodies_are_refused_with_413(client: httpx.AsyncClient) -> None:  # noqa: F811
    limit = settings.scan_max_bytes + MULTIPART_SLACK
    # Declared size over the limit: refused before the body is read
    r = await client.post("/vision/scans", content=b"x", headers={"content-length": str(limit + 1), "content-type": "multipart/form-data; boundary=b"})
    assert r.status_code == 413 and r.json()["code"] == "payload_too_large"
    vi = {"content-length": str(limit + 1), "content-type": "multipart/form-data; boundary=b", "accept-language": "vi"}
    assert (await client.post("/vision/scans", content=b"x", headers=vi)).json()["detail"].startswith("Dữ liệu gửi lên quá")

    # No Content-Length (chunked): counted while it streams and cut off at the limit
    async def chunks() -> AsyncIterator[bytes]:
        for _ in range(3):
            yield b"x" * (DEFAULT_MAX // 2)

    r = await client.post("/auth/login", content=chunks(), headers={"content-type": "application/json"})
    assert r.status_code == 413, r.text


def test_every_photo_route_takes_a_full_size_photo() -> None:
    """Read from the API schema, so a new upload route left at the 1 MiB limit of JSON bodies fails here."""
    paths = app.openapi()["paths"].items()
    uploads = [p for p, item in paths if "multipart/form-data" in item.get("post", {}).get("requestBody", {}).get("content", {})]
    assert len(uploads) >= 4
    for path in uploads:
        assert max_body("POST", path.format_map(AnyId())) == settings.scan_max_bytes + MULTIPART_SLACK, path
    assert max_body("POST", "/api/v1/meals") == max_body("GET", "/api/v1/vision/scans") == DEFAULT_MAX


async def test_validation_errors_are_readable_and_never_echo_the_input(client: httpx.AsyncClient) -> None:  # noqa: F811
    body = {"full_name": " A ", "email": "x@example.com", "password": " secret12 "}
    r = await client.post("/auth/register", json=body, headers={"accept-language": "vi-VN,vi;q=0.9"})
    assert r.status_code == 422
    errors = {e["loc"][-1]: e["msg"] for e in r.json()["detail"]}
    assert errors["full_name"] == "Cần ít nhất 2 ký tự"  # trimmed first: " A " is one character
    assert errors["password"] == "Mật khẩu không được bắt đầu hoặc kết thúc bằng khoảng trắng"
    assert "secret12" not in r.text and all("input" not in e for e in r.json()["detail"])
    r = await client.post("/auth/register", json={**body, "full_name": "An", "password": "x" * 65})
    assert r.json()["detail"][0]["msg"] == "At most 64 characters"
    r = await client.post("/auth/register", json={**body, "full_name": "An", "email": "not-an-email"}, headers={"accept-language": "vi"})
    assert {e["loc"][-1]: e["msg"] for e in r.json()["detail"]}["email"] == "Email không hợp lệ"


async def test_units_quantities_and_paging(client: httpx.AsyncClient) -> None:  # noqa: F811
    email = f"limits-{uuid.uuid4().hex[:8]}@example.com"
    try:
        r = await sign_up(client, {"full_name": "Lim", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        section = (await client.get("/storage/locations", headers=auth)).json()[0]["sections"][0]["id"]
        new = {"storage_section_id": section, "quantity": 1, "custom_name": "Soup", "unit": "pcs"}
        assert (await client.post("/inventory/entries", headers=auth, json=new)).status_code == 201
        assert (await client.post("/inventory/entries", headers=auth, json={**new, "unit": "litre"})).status_code == 422
        assert (await client.post("/inventory/entries", headers=auth, json={**new, "quantity": 10_001})).status_code == 422
        assert (await client.post("/inventory/entries", headers=auth, json={**new, "custom_name": "x" * 101})).status_code == 422
        assert (await client.post("/inventory/entries", headers=auth, json={**new, "custom_name": "Rice"})).status_code == 201
        assert len((await client.get("/inventory/entries?limit=1", headers=auth)).json()) == 1
        assert len((await client.get("/inventory/entries?limit=1&offset=1", headers=auth)).json()) == 1
        assert (await client.get("/inventory/entries?limit=501", headers=auth)).status_code == 422
        assert (await client.get("/vision/scans?limit=101", headers=auth)).status_code == 422
        assert (await client.get("/advisory/notifications?offset=-1", headers=auth)).status_code == 422
    finally:
        await delete_accounts(email)


async def test_an_entry_edit_cannot_empty_a_required_field(client: httpx.AsyncClient) -> None:  # noqa: F811
    """null for a field that must have a value is a readable 422, not a 500 from the database; a finished entry stays."""
    email = f"limits-{uuid.uuid4().hex[:8]}@example.com"
    try:
        r = await sign_up(client, {"full_name": "Lim", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        section = (await client.get("/storage/locations", headers=auth)).json()[0]["sections"][0]["id"]
        new = {"storage_section_id": section, "quantity": 2, "custom_name": "Soup", "unit": "pcs"}
        url = f"/inventory/entries/{(await client.post('/inventory/entries', headers=auth, json=new)).json()['id']}"
        for field in ("quantity", "unit", "storage_section_id"):
            r = await client.patch(url, headers={**auth, "Accept-Language": "vi"}, json={field: None})
            assert r.status_code == 422 and r.json()["detail"][0]["msg"] == "Không được để trống", field
        assert (await client.patch(url, headers=auth, json={"custom_name": None})).status_code == 422  # typed by hand: needs a name
        assert (await client.patch(url, headers=auth, json={"expiry_date": None})).status_code == 200  # may be emptied
        assert (await client.post(f"{url}/consume", headers=auth, json={"quantity_used": 2})).status_code == 200
        r = await client.patch(url, headers=auth, json={"freshness_state": "Rotten"})
        assert r.status_code == 422 and r.json()["detail"] == "This entry is already consumed"
    finally:
        await delete_accounts(email)


async def test_domain_errors_speak_the_language_asked_for(client: httpx.AsyncClient) -> None:  # noqa: F811
    wrong = {"email": f"nobody-{uuid.uuid4().hex[:8]}@example.com", "password": "wrong-pass-1"}
    r = await client.post("/auth/login", json=wrong, headers={"accept-language": "vi"})
    assert r.status_code == 401 and r.json() == {"detail": "Sai email hoặc mật khẩu", "code": "unauthorized"}
    assert (await client.post("/auth/login", json=wrong)).json()["detail"] == "Wrong email or password"
    assert translate("Cá hồi is spoiled: throw it away", "vi") == "Cá hồi đã hỏng: bỏ đi nhé"  # a name inside
    assert translate("Something new", "vi") == "Something new"  # not in the table: stays English


def test_a_refusal_uses_up_no_limit() -> None:
    mine, everyone = rate_limit.Limit(5, 60, "mine"), rate_limit.Limit(1, 60, "everyone")
    rate_limit.spend((mine, "me", 1), (everyone, "all", 1))
    with pytest.raises(TooManyRequests, match="everyone"):
        rate_limit.spend((mine, "me", 1), (everyone, "all", 1))
    assert mine._hits["me"][1] == 1  # the server-wide 429 did not take one of the user's own
    calls = rate_limit.Limit(rate_limit.CHAT_CALLS + 1, 60, "calls")
    calls.hit("all", rate_limit.CHAT_CALLS)  # a chat message costs several model calls
    with pytest.raises(TooManyRequests):
        calls.hit("all", rate_limit.CHAT_CALLS)
    calls.hit("all")  # one still fits


async def test_one_address_cannot_lock_an_email_out(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    """10 tries per email and address; wrong passwords from every address together have their own, larger cap."""

    def from_ip(ip: str) -> httpx.AsyncClient:
        return httpx.AsyncClient(transport=httpx.ASGITransport(app=app, client=(ip, 1)), base_url="http://test/api/v1")

    email = f"lock-{uuid.uuid4().hex[:8]}@example.com"
    owner = client  # from 127.0.0.1
    async with from_ip("10.7.0.1") as attacker:
        try:
            assert (await sign_up(owner, {"full_name": "Lock", "email": email, "password": "secret123"})).status_code == 200
            wrong = {"email": email, "password": "wrong-pass-1"}
            codes = [(await attacker.post("/auth/login", json=wrong)).status_code for _ in range(11)]
            assert codes == [401] * 10 + [429]
            assert (await owner.post("/auth/login", json={**wrong, "password": "secret123"})).status_code == 200

            monkeypatch.setattr(identity_router, "LOGIN_FAILS", rate_limit.Limit(2, 60, "Too many wrong passwords"))
            for _ in range(3):  # a right password is not a failure
                assert (await owner.post("/auth/login", json={**wrong, "password": "secret123"})).status_code == 200
            async with from_ip("10.7.0.3") as other, from_ip("10.7.0.4") as third:
                assert (await other.post("/auth/login", json=wrong)).status_code == 401
                assert (await third.post("/auth/login", json=wrong)).status_code == 401
                assert (await owner.post("/auth/login", json={**wrong, "password": "secret123"})).status_code == 429
        finally:
            await delete_accounts(email)
