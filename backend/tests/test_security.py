import uuid
from collections.abc import AsyncIterator

import httpx
import pytest
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.db import SessionLocal
from app.core.deps import SESSION_COOKIE
from app.main import app
from app.modules.inventory.interfaces.shopping_router import _cell
from tests.accounts import delete_accounts


def test_csv_cells_that_look_like_formulas_stay_text() -> None:
    for evil in ("=HYPERLINK(\"http://x\")", "+1+1", "-2", "@SUM(A1)", "\t=1", "\r=1"):
        assert _cell(evil) == "'" + evil
    assert _cell("Tomato") == "Tomato" and _cell("") == "" and _cell("Cà chua - chín") == "Cà chua - chín"


@pytest.fixture
async def client() -> AsyncIterator[httpx.AsyncClient]:
    try:
        async with SessionLocal() as s:
            await s.execute(text("SELECT 1"))
    except (OSError, SQLAlchemyError):
        pytest.skip("Postgres is not running")
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test/api/v1") as c:
        yield c


async def test_web_session_is_an_httponly_cookie(client: httpx.AsyncClient) -> None:
    email = f"cookie-{uuid.uuid4().hex[:10]}@example.com"
    try:
        r = await client.post("/auth/register", json={"full_name": "Cookie", "email": email, "password": "secret123"})
        assert r.status_code == 201
        header = r.headers["set-cookie"].lower()
        assert header.startswith(f"{SESSION_COOKIE}=") and "httponly" in header and "samesite=lax" in header
        assert "secure" not in header  # http in dev and tests; Secure only when ENV=production

        me = await client.get("/users/me")  # no Authorization header: the cookie alone signs the request
        assert me.status_code == 200 and me.json()["email"] == email

        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test/api/v1", cookies={SESSION_COOKIE: "not-a-jwt"}) as forged:
            assert (await forged.get("/users/me")).status_code == 401

        out = await client.post("/auth/logout")
        assert out.status_code == 204 and all("max-age=0" in c.lower() for c in out.headers.get_list("set-cookie"))
        assert SESSION_COOKIE not in client.cookies
    finally:
        await delete_accounts(email)
