"""Shopping list, waste report and barcode lookup: domain rules plus one HTTP flow against the dev database."""

import uuid
from datetime import UTC, date, datetime
from decimal import Decimal

import httpx
import pytest

from app.modules.inventory.domain import reports
from app.modules.inventory.domain.entities import BarcodeLookup, Finished, OutcomeRow
from app.modules.inventory.infrastructure import openfoodfacts
from tests.accounts import delete_accounts
from tests.test_api_flow import client  # noqa: F401  # the shared HTTP fixture


def _row(day: int, kind: str, name: str, category: str | None) -> OutcomeRow:
    return OutcomeRow(datetime(2026, 11, day, 12, tzinfo=UTC), kind, name, category, Decimal(1), "pcs", None)  # type: ignore[arg-type]


def test_waste_report_counts_records_by_category_and_week() -> None:
    start, end = reports.month_range("2026-11")
    assert (start, end) == (date(2026, 11, 1), date(2026, 12, 1)) and reports.month_range("2026-12")[1] == date(2027, 1, 1)
    rows = [_row(2, "consumed", "Milk", "Dairy & Eggs"), _row(3, "discarded", "Milk", "Dairy & Eggs"), _row(10, "discarded", "Kimchi", None), _row(10, "discarded", "Milk", "Dairy & Eggs")]
    r = reports.waste_report(rows, start, end)
    assert (r.used, r.discarded, r.waste_rate) == (1, 3, 0.75)
    assert [(c.category, c.used, c.discarded) for c in r.by_category] == [("Dairy & Eggs", 1, 2), ("Other", 0, 1)]
    assert [(w.name, w.times) for w in r.top_discarded] == [("Milk", 2), ("Kimchi", 1)]
    assert r.weeks[0].week_start == date(2026, 10, 26) and len(r.weeks) == 6  # Nov 1 is a Sunday: its week starts in October
    assert (r.weeks[1].week_start, r.weeks[1].used, r.weeks[1].discarded) == (date(2026, 11, 2), 1, 1)
    assert sum(w.discarded for w in r.weeks) == 3 and reports.waste_report([], start, end).waste_rate is None


def test_suggestions_skip_stock_and_list_and_keep_latest() -> None:
    at = lambda d: datetime(2026, 11, d, tzinfo=UTC)
    finished = [
        Finished("Milk", None, "l", "Fridge", "consumed", at(1)),
        Finished("milk", None, "l", "Fridge", "discarded", at(5)),
        Finished("Eggs", None, "pcs", "Fridge", "consumed", at(3)),
        Finished("Rice", None, "kg", "Pantry", "consumed", at(4)),
    ]
    out = reports.suggestions(finished, in_stock={"eggs"}, on_list={"rice"})
    assert [(f.name, f.outcome) for f in out] == [("milk", "discarded")]


def test_gtin_check_digit() -> None:
    assert reports.valid_gtin("3017620422003") and reports.valid_gtin("8934588232114")  # Nutella, Sting (Vietnam)
    assert reports.valid_gtin("96385074") and reports.valid_gtin("036000291452")  # EAN-8, UPC-A
    assert not reports.valid_gtin("8934588232115")  # one digit off
    assert not any(reports.valid_gtin("8934588232114"[:n]) for n in (8, 9, 10, 11))  # typed half-way
    assert reports.valid_gtin("893458823211")  # a 12-digit prefix can pass by chance (1 in 10): the UI also waits for a pause


def test_open_food_facts_categories() -> None:
    assert reports.category_from_tags(["en:dairies", "en:milks"]) == "Dairy & Eggs"
    assert reports.category_from_tags(["en:plant-based-foods", "en:cereals-and-potatoes", "en:pastas"]) == "Dry Goods"
    assert reports.category_from_tags(["en:beverages"]) == "Other"


async def test_shopping_flow_report_and_barcode(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    email = f"s-{uuid.uuid4().hex[:10]}@example.com"
    calls: list[str] = []

    async def fake_lookup(code: str) -> BarcodeLookup:
        calls.append(code)
        return BarcodeLookup(code, True, "Fresh Milk", "Vinamilk", "1 L", "Dairy & Eggs", None)

    monkeypatch.setattr(openfoodfacts, "lookup", fake_lookup)
    body = f"89{uuid.uuid4().int % 10**10:010d}"  # unique per run so the cache starts empty
    code = next(body + str(d) for d in range(10) if reports.valid_gtin(body + str(d)))
    try:
        r = await client.post("/auth/register", json={"full_name": "Sh", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}

        # Add, de-duplicate by name, buy into the freezer
        a = (await client.post("/shopping/items", headers=auth, json={"name": "Dumplings", "zone": "Freezer", "quantity": 2, "unit": "pack"})).json()
        again = await client.post("/shopping/items", headers=auth, json={"name": "dumplings"})
        assert again.json()["id"] == a["id"]
        r = await client.post(f"/shopping/items/{a['id']}/buy", headers=auth, json={"expiry_date": "2027-01-31"})
        assert r.status_code == 201, r.text
        entry = r.json()
        assert (entry["name"], entry["zone"], entry["quantity"], entry["unit"], entry["freshness_state"]) == ("Dumplings", "Freezer", 2, "pack", None)
        assert (await client.post(f"/shopping/items/{a['id']}/buy", headers=auth, json={})).status_code == 409
        listed = (await client.get("/shopping/items", headers=auth)).json()
        assert [(i["name"], i["is_done"]) for i in listed] == [("Dumplings", True)]  # ticked off, still visible

        # Throw it all away: it shows up as a suggestion and in the month's report
        await client.post(f"/inventory/entries/{entry['id']}/discard", headers=auth, json={"quantity_used": 2, "reason": "freezer burn"})
        sug = (await client.get("/shopping/suggestions", headers=auth)).json()
        assert [(s["name"], s["outcome"], s["zone"]) for s in sug] == [("Dumplings", "discarded", "Freezer")]
        month = f"{date.today():%Y-%m}"
        rep = (await client.get(f"/inventory/report?month={month}", headers=auth)).json()
        assert (rep["discarded"], rep["waste_rate"], rep["top_discarded"]) == (1, 1.0, [{"name": "Dumplings", "times": 1}])
        csv = await client.get(f"/inventory/report.csv?month={month}", headers=auth)
        assert csv.headers["content-type"].startswith("text/csv") and "thrown away,Dumplings,,2,pack,freezer burn" in csv.text.replace('"', "")
        assert (await client.get("/inventory/report?month=2026-13", headers=auth)).status_code == 422

        # Barcode: looked up once, then served from the cache
        for _ in range(2):
            b = (await client.get(f"/catalog/barcode/{code}")).json()
            assert (b["found"], b["name"], b["category"]) == (True, "Fresh Milk", "Dairy & Eggs")
        assert calls == [code]
        assert (await client.get("/catalog/barcode/12ab")).status_code == 422
        assert (await client.get(f"/catalog/barcode/{code[:-1]}{(int(code[-1]) + 1) % 10}")).status_code == 422  # bad check digit
        assert calls == [code]  # nothing invalid reached Open Food Facts
    finally:
        await delete_accounts(email)
