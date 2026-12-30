import os

# Before any app import: the engine reads ENV at import time and disables pooling for tests (one loop per test)
os.environ["ENV"] = "test"
# Never a real mailbox, whatever .env says: the codes are caught by the `mails` fixture below
os.environ["SMTP_USER"] = os.environ["SMTP_PASSWORD"] = ""
os.environ["REGISTER_HOURLY_LIMIT"] = "1000"  # the suite registers many throw-away accounts from one address
os.environ["AI_SERVER_DAILY_LIMIT"] = "100000"  # every scan, dish photo and chat of the suite counts against it
# The suite sends hundreds of requests a minute from one address; tests/test_limits.py checks the limits themselves
for _name in ("RATE_LIMIT_AUTH_PER_MINUTE", "RATE_LIMIT_HEAVY_PER_MINUTE", "RATE_LIMIT_DEFAULT_PER_MINUTE"):
    os.environ[_name] = "100000"


import pytest

from tests import accounts


@pytest.fixture(autouse=True)
def mails(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, str, str, str]]:
    """Catches every mail the routes send: (to, kind, language, code)."""
    from app.modules.identity.interfaces import router

    async def keep(to: str, kind: str, language: str, code: str = "") -> None:
        accounts.SENT.append((to, kind, language, code))

    accounts.SENT.clear()
    monkeypatch.setattr(router, "_mail", keep)
    return accounts.SENT
