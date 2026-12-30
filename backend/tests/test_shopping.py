"""Shopping list, waste report and barcode lookup: domain rules plus one HTTP flow against the dev database."""

import uuid
from datetime import UTC, date, datetime
from decimal import Decimal

import httpx
import pytest

from app.modules.advisory.domain.shopping_ideas import Idea, clean
from app.modules.inventory.domain import reports
from app.modules.inventory.domain.entities import BarcodeLookup, Finished, OutcomeRow
from app.modules.inventory.domain.shopping import merged
from app.modules.inventory.infrastructure import openfoodfacts
from tests.accounts import delete_accounts, sign_up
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


def test_merged_sums_units_that_convert() -> None:
    D = Decimal
    assert merged(D(6), "pcs", D(4), "pcs") == 10
    assert merged(D(500), "g", D(1), "kg") == 1500 and merged(D(1), "kg", D(500), "g") == D("1.5")
    assert merged(D(2), "pack", None, None) == 3  # a bare name adds one of the open item's unit
    assert merged(None, None, D(2), "pcs") == 3
    assert merged(D(500), "g", D(2), "pack") is None  # no conversion: a second row


def test_clean_ideas_drops_allergens_duplicates_and_figures() -> None:
    raw = [
        Idea("Tôm sú", Decimal(500), "g", "Fridge", "Seafood", "Thêm đạm cho mục tiêu của bạn"),
        Idea("Trứng gà", Decimal(10), "pcs", "Fridge", "Dairy & Eggs", "Bạn vừa dùng hết"),
        Idea("trứng gà", Decimal(6), "pcs", "Fridge", "Dairy & Eggs", "Again"),
        Idea("Sữa chua", Decimal(4), "box", "Shelf", "Snacks", "Có 120 kcal mỗi hộp"),
        Idea("Rau muống", Decimal(-1), "bunch", "Fridge", "Vegetables", "Cho món xào"),
        Idea("Cải thìa", Decimal(1), "bunch", "Fridge", "Vegetables", "x"),
    ] + [Idea(f"Food {k}", Decimal(1), "pcs", "Fridge", "Other", "y") for k in range(5)]
    out = clean(raw, allergies=["tôm"], on_list={"Cải thìa"})
    assert [i.name for i in out] == ["Trứng gà", "Sữa chua", "Rau muống", "Food 0", "Food 1", "Food 2"]  # at most six
    yogurt = out[1]
    assert (yogurt.unit, yogurt.zone, yogurt.category, yogurt.reason) == ("pcs", "Fridge", "Other", "")  # a figure never shows
    assert out[2].quantity == 1
    assert [i.name for i in clean(raw[:3], allergies=["Cua, tôm"], on_list=set())] == ["Trứng gà"]  # one field, two allergies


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
        r = await sign_up(client, {"full_name": "Sh", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}

        # The shared list sums the same food: a bare name adds one, a unit that converts is summed, others are a new row
        a = (await client.post("/shopping/items", headers=auth, json={"name": "Dumplings", "zone": "Freezer", "quantity": 2, "unit": "pack"})).json()
        assert (a["added_by"], a["category"]) == (["Sh"], "Other")
        again = (await client.post("/shopping/items", headers=auth, json={"name": "dumplings"})).json()
        assert (again["id"], again["quantity"], again["added_by"]) == (a["id"], 3, ["Sh"])
        await client.post("/shopping/items", headers=auth, json={"name": "Milk", "quantity": 500, "unit": "ml"})
        milk = (await client.post("/shopping/items", headers=auth, json={"name": "milk", "quantity": 1, "unit": "l"})).json()
        assert (milk["quantity"], milk["unit"]) == (1500, "ml")
        other = (await client.post("/shopping/items", headers=auth, json={"name": "Milk", "quantity": 2, "unit": "pack"})).json()
        assert other["id"] != milk["id"]

        # Ticking off only marks it bought: nothing is stocked, and it stays on the list
        r = await client.patch(f"/shopping/items/{a['id']}", headers=auth, json={"is_done": True})
        assert r.status_code == 200 and r.json()["is_done"] is True
        assert (await client.get("/inventory/entries", headers=auth)).json() == []
        listed = (await client.get("/shopping/items", headers=auth)).json()
        assert [(i["name"], i["is_done"]) for i in listed][-1] == ("Dumplings", True)

        # Throw a stocked one away: it shows up as a suggestion and in the month's report
        sec = (await client.get("/storage/locations", headers=auth)).json()[0]["sections"][0]["id"]
        made = await client.post("/inventory/entries", headers=auth, json={"storage_section_id": sec, "custom_name": "Dumplings", "quantity": 2, "unit": "pack"})
        assert made.status_code == 201, made.text
        # Stocked by hand or barcode: what was bought leaves the list, also when the stocked name says more
        assert [i["name"] for i in (await client.get("/shopping/items", headers=auth)).json() if i["is_done"]] == []
        await client.patch(f"/shopping/items/{milk['id']}", headers=auth, json={"is_done": True})
        await client.post("/inventory/entries", headers=auth, json={"storage_section_id": sec, "custom_name": "Milkfish", "quantity": 1, "unit": "pcs"})
        assert milk["id"] in [i["id"] for i in (await client.get("/shopping/items", headers=auth)).json()]
        await client.post("/inventory/entries", headers=auth, json={"storage_section_id": sec, "custom_name": "Milk Vinamilk 1 l", "quantity": 1, "unit": "l"})
        assert [i["id"] for i in (await client.get("/shopping/items", headers=auth)).json()] == [other["id"]]  # still to buy: it stays
        entry = made.json()
        await client.post(f"/inventory/entries/{entry['id']}/discard", headers=auth, json={"quantity_used": 2, "reason": "freezer burn"})
        sug = (await client.get("/shopping/suggestions", headers=auth)).json()
        assert [(s["name"], s["outcome"]) for s in sug] == [("Dumplings", "discarded")]
        month = f"{date.today():%Y-%m}"
        rep = (await client.get(f"/inventory/report?month={month}", headers=auth)).json()
        assert (rep["discarded"], rep["waste_rate"], rep["top_discarded"]) == (1, 1.0, [{"name": "Dumplings", "times": 1}])
        assert rep["by_member"] == [{"name": "Sh", "used": 0, "discarded": 1}]  # who threw it away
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


async def test_ideas_filtered_to_nothing_still_use_the_day(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    """Every idea an allergen: nothing is stored, so the stored batch cannot say "asked today"; the model is still called
    at most 3 times a day (a failed call may be tried again)."""
    email = f"i-{uuid.uuid4().hex[:10]}@example.com"
    asked: list[str] = []

    class OnlyPeanuts:
        async def ideas(self, context: str, people: int, language: str) -> list[Idea]:
            asked.append(context)
            return [Idea("Đậu phộng", Decimal(200), "g", "Pantry", "Dry Goods", "Ăn vặt")]

    monkeypatch.setattr("app.modules.advisory.interfaces.ideas_router.get_idea_writer", lambda: OnlyPeanuts())
    try:
        r = await sign_up(client, {"full_name": "Id", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}"}
        assert (await client.patch("/users/me/kitchen-profile", headers=auth, json={"allergies": ["đậu phộng"]})).status_code == 200
        codes = [(await client.post("/shopping/ideas", headers=auth)).status_code for _ in range(5)]
        assert codes == [200, 200, 200, 429, 429] and len(asked) == 3
    finally:
        await delete_accounts(email)


async def test_ai_ideas_once_a_day_then_added_or_dismissed(client: httpx.AsyncClient, monkeypatch: pytest.MonkeyPatch) -> None:  # noqa: F811
    email = f"i-{uuid.uuid4().hex[:10]}@example.com"
    asked: list[str] = []

    class Fake:
        async def ideas(self, context: str, people: int, language: str) -> list[Idea]:
            asked.append(context)
            return [
                Idea("Trứng gà", Decimal(10), "pcs", "Fridge", "Dairy & Eggs", "Thêm đạm"),
                Idea("Đậu phộng", Decimal(200), "g", "Pantry", "Dry Goods", "Ăn vặt"),
                Idea("Cải thìa", Decimal(2), "bunch", "Fridge", "Vegetables", "Cho món xào"),
            ]

    monkeypatch.setattr("app.modules.advisory.interfaces.ideas_router.get_idea_writer", lambda: Fake())
    try:
        r = await sign_up(client, {"full_name": "Id", "email": email, "password": "secret123"})
        auth = {"Authorization": f"Bearer {r.json()['access_token']}", "Accept-Language": "vi"}
        assert (await client.patch("/users/me/kitchen-profile", headers=auth, json={"allergies": ["đậu phộng"]})).status_code == 200
        assert (await client.get("/shopping/ideas", headers=auth)).json() == {"ideas": [], "can_ask": True}

        got = (await client.post("/shopping/ideas", headers=auth)).json()
        assert [i["name"] for i in got["ideas"]] == ["Trứng gà", "Cải thìa"] and got["can_ask"] is False  # the allergen is gone
        assert "đậu phộng" in asked[0]  # the model is told the allergy too
        assert (await client.post("/shopping/ideas", headers=auth)).status_code == 429  # once a day
        assert len(asked) == 1

        eggs, greens = got["ideas"]
        item = await client.post(f"/shopping/ideas/{eggs['id']}/add", headers=auth, json={"quantity": 12})
        assert item.status_code == 201 and (item.json()["name"], item.json()["quantity"], item.json()["category"]) == ("Trứng gà", 12, "Dairy & Eggs")
        assert (await client.delete(f"/shopping/ideas/{greens['id']}", headers=auth)).status_code == 204
        assert (await client.get("/shopping/ideas", headers=auth)).json() == {"ideas": [], "can_ask": False}
        assert (await client.post(f"/shopping/ideas/{eggs['id']}/add", headers=auth, json={})).status_code == 404
    finally:
        await delete_accounts(email)
