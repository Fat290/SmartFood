import csv
import io
import uuid
from dataclasses import asdict
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Path, Query, Response, status

from app.core import events
from app.core.deps import (
    CurrentHouseholdId,
    CurrentUserId,
    PageLimit,
    PageOffset,
    SessionDep,
)
from app.core.exceptions import InvalidInput
from app.modules.inventory.application import shopping
from app.modules.inventory.domain import reports
from app.modules.inventory.domain.entities import ShoppingItem
from app.modules.inventory.infrastructure import openfoodfacts
from app.modules.inventory.infrastructure.repository import (
    SqlBarcodeCache,
    SqlCatalogRepository,
    SqlEntryRepository,
    SqlRecordRepository,
    SqlShoppingRepository,
)
from app.modules.inventory.interfaces.schemas import (
    BarcodeRead,
    KitchenActivityRead,
    ShoppingItemCreate,
    ShoppingItemRead,
    ShoppingItemUpdate,
    SuggestionRead,
    WasteReportRead,
)

shopping_router = APIRouter(prefix="/shopping", tags=["shopping"])
reports_router = APIRouter(prefix="/inventory", tags=["inventory"])
barcode_router = APIRouter(prefix="/catalog", tags=["catalog"])

Month = Annotated[str, Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$", description="YYYY-MM", examples=["2026-11"])]


def _now() -> datetime:
    return datetime.now().astimezone()


async def _read_all(repo: SqlShoppingRepository, items: list[ShoppingItem]) -> list[ShoppingItemRead]:
    names = await repo.names({u for i in items for u in i.added_by})
    return [
        ShoppingItemRead(
            **{
                **asdict(item),
                "quantity": float(item.quantity) if item.quantity is not None else None,
                "category": item.category or "Other",
                "added_by": [names[u] for u in item.added_by if u in names],
            }
        )
        for item in items
    ]


async def item_read(repo: SqlShoppingRepository, item: ShoppingItem) -> ShoppingItemRead:
    return (await _read_all(repo, [item]))[0]


@shopping_router.get("/items", response_model=list[ShoppingItemRead])
async def list_items(
    session: SessionDep, household_id: CurrentHouseholdId, limit: PageLimit = 100, offset: PageOffset = 0
) -> list[ShoppingItemRead]:
    """The household's shared list: open items first, then the bought ones (they stay until a scan stocks them or they
    are removed). The app shows the whole list, so the default page is the largest one."""
    repo = SqlShoppingRepository(session)
    return await _read_all(repo, await shopping.list_items(repo, household_id, limit, offset))


@shopping_router.post("/items", response_model=ShoppingItemRead, status_code=status.HTTP_201_CREATED)
async def add_item(body: ShoppingItemCreate, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId) -> ShoppingItemRead:
    """Add something to buy. A food already open on the list (same name, a unit that converts) gets the amount added
    and this person among its adders instead of a second row."""
    repo = SqlShoppingRepository(session)
    item = await shopping.add_item(
        repo,
        SqlCatalogRepository(session),
        household_id,
        user_id,
        **{**body.model_dump(), "quantity": Decimal(str(body.quantity)) if body.quantity else None},
    )
    events.publish(household_id, user_id, "shopping", "added", item.name)
    return await item_read(repo, item)


@shopping_router.patch("/items/{item_id}", response_model=ShoppingItemRead)
async def update_item(
    item_id: uuid.UUID, body: ShoppingItemUpdate, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId
) -> ShoppingItemRead:
    """Change the fields sent; is_done marks it bought (stocking it is a scan of the shopping)."""
    changes = body.model_dump(exclude_unset=True, exclude_none=True)
    if "quantity" in changes:
        changes["quantity"] = Decimal(str(changes["quantity"]))
    repo = SqlShoppingRepository(session)
    item = await shopping.update_item(repo, household_id, item_id, changes, _now())
    action = ("bought" if item.is_done else "unbought") if "is_done" in changes else "updated"
    events.publish(household_id, user_id, "shopping", action, item.name)
    return await item_read(repo, item)


@shopping_router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: uuid.UUID, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId) -> Response:
    await shopping.delete_item(SqlShoppingRepository(session), household_id, item_id)
    events.publish(household_id, user_id, "shopping", "removed")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@shopping_router.get("/suggestions", response_model=list[SuggestionRead])
async def list_suggestions(session: SessionDep, household_id: CurrentHouseholdId) -> list[SuggestionRead]:
    """Foods used up or thrown away in the last 14 days that are neither in stock nor on the list."""
    found = await shopping.suggestions(
        SqlRecordRepository(session), SqlEntryRepository(session), SqlShoppingRepository(session), household_id, date.today()
    )
    return [SuggestionRead.model_validate(asdict(f)) for f in found]


@reports_router.get("/report", response_model=WasteReportRead)
async def waste_report(month: Month, session: SessionDep, household_id: CurrentHouseholdId) -> WasteReportRead:
    """Waste report for a month: used vs thrown away, by category, the foods thrown away most and per week.
    Counts records, not amounts, since units differ between foods."""
    report, _ = await shopping.waste_report(SqlRecordRepository(session), household_id, month)
    return WasteReportRead(month=month, **asdict(report))


@reports_router.get("/activity", response_model=KitchenActivityRead)
async def kitchen_activity(session: SessionDep, household_id: CurrentHouseholdId) -> KitchenActivityRead:
    """The shared kitchen's feed: who put food in, used it, threw it away or put it on the shopping list in the last
    7 days, and how many of each every person did in 30 days."""
    feed, members = await shopping.activity(SqlRecordRepository(session), household_id, _now())
    return KitchenActivityRead.model_validate({"events": [asdict(a) for a in feed], "members": [asdict(m) for m in members]})


def _cell(value: str) -> str:
    """CSV injection (OWASP): Excel and Sheets run a cell that starts with = + - @ (or a tab / CR before one) as a
    formula. Food names and reasons are typed by users, so such a cell gets a leading apostrophe and stays text."""
    return "'" + value if value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


@reports_router.get("/report.csv", response_class=Response, responses={200: {"content": {"text/csv": {}}}})
async def waste_report_csv(month: Month, session: SessionDep, household_id: CurrentHouseholdId) -> Response:
    """Every usage and waste record of the month as CSV (UTF-8 with BOM, so Excel shows Vietnamese names)."""
    _, rows = await shopping.waste_report(SqlRecordRepository(session), household_id, month)
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["date", "outcome", "food", "category", "quantity", "unit", "reason", "by"])
    for r in rows:
        w.writerow([r.at.date().isoformat(), "used" if r.kind == "consumed" else "thrown away", _cell(r.name), _cell(r.category or ""), r.quantity.normalize(), r.unit, _cell(r.reason or ""), _cell(r.by or "")])
    return Response(
        "﻿" + out.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="waste-{month}.csv"'},
    )


@barcode_router.get("/barcode/{code}", response_model=BarcodeRead)
async def lookup_barcode(code: Annotated[str, Path(pattern=r"^\d{8,14}$", description="EAN-8, EAN-13, UPC-A or GTIN-14 digits")], session: SessionDep) -> BarcodeRead:
    """Name, brand, pack size and category of a packaged product from Open Food Facts (cached 30 days). The
    best-before date is not in any database: the user types it from the pack."""
    if not reports.valid_gtin(code):
        raise InvalidInput("This is not a valid barcode: check the digits under the bars")
    found = await shopping.barcode(SqlBarcodeCache(session), openfoodfacts.lookup, code, _now())
    return BarcodeRead.model_validate(asdict(found))
