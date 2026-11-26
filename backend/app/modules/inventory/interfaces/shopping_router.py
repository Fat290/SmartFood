import csv
import io
import uuid
from dataclasses import asdict
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Path, Query, Response, status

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
    SqlStorageRepository,
)
from app.modules.inventory.interfaces.router import entry_read
from app.modules.inventory.interfaces.schemas import (
    BarcodeRead,
    BuyRequest,
    EntryRead,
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


def _read(item: ShoppingItem) -> ShoppingItemRead:
    d = asdict(item)
    return ShoppingItemRead(**{**d, "quantity": float(item.quantity) if item.quantity is not None else None})


@shopping_router.get("/items", response_model=list[ShoppingItemRead])
async def list_items(
    session: SessionDep, household_id: CurrentHouseholdId, limit: PageLimit = 100, offset: PageOffset = 0
) -> list[ShoppingItemRead]:
    """The household's list: open items first, then what was ticked off in the last 12 hours. The app shows the
    whole list, so the default page is the largest one."""
    return [_read(i) for i in await shopping.list_items(SqlShoppingRepository(session), household_id, _now(), limit, offset)]


@shopping_router.post("/items", response_model=ShoppingItemRead, status_code=status.HTTP_201_CREATED)
async def add_item(body: ShoppingItemCreate, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId) -> ShoppingItemRead:
    """Add something to buy. A name already open on the list returns that item instead of a duplicate."""
    item = await shopping.add_item(
        SqlShoppingRepository(session),
        SqlCatalogRepository(session),
        household_id,
        user_id,
        **{**body.model_dump(), "quantity": Decimal(str(body.quantity)) if body.quantity else None},
    )
    return _read(item)


@shopping_router.patch("/items/{item_id}", response_model=ShoppingItemRead)
async def update_item(item_id: uuid.UUID, body: ShoppingItemUpdate, session: SessionDep, household_id: CurrentHouseholdId) -> ShoppingItemRead:
    """Change the fields sent; is_done ticks it off without putting it into stock."""
    changes = body.model_dump(exclude_unset=True, exclude_none=True)
    if "quantity" in changes:
        changes["quantity"] = Decimal(str(changes["quantity"]))
    return _read(await shopping.update_item(SqlShoppingRepository(session), household_id, item_id, changes, _now()))


@shopping_router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: uuid.UUID, session: SessionDep, household_id: CurrentHouseholdId) -> Response:
    await shopping.delete_item(SqlShoppingRepository(session), household_id, item_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@shopping_router.post("/items/{item_id}/buy", response_model=EntryRead, status_code=status.HTTP_201_CREATED)
async def buy_item(
    item_id: uuid.UUID, body: BuyRequest, session: SessionDep, household_id: CurrentHouseholdId, user_id: CurrentUserId
) -> EntryRead:
    """Bought it: tick it off and put it into stock in its zone, not yet checked for freshness."""
    entry = await shopping.buy_item(
        SqlShoppingRepository(session),
        SqlEntryRepository(session),
        SqlStorageRepository(session),
        SqlCatalogRepository(session),
        household_id,
        user_id,
        item_id,
        body.expiry_date,
        _now(),
    )
    return entry_read(entry)


@shopping_router.get("/suggestions", response_model=list[SuggestionRead])
async def list_suggestions(session: SessionDep, household_id: CurrentHouseholdId) -> list[SuggestionRead]:
    """Foods used up or thrown away in the last 14 days that are neither in stock nor on the list."""
    found = await shopping.suggestions(
        SqlRecordRepository(session), SqlEntryRepository(session), SqlShoppingRepository(session), household_id, date.today(), _now()
    )
    return [SuggestionRead.model_validate(asdict(f)) for f in found]


@reports_router.get("/report", response_model=WasteReportRead)
async def waste_report(month: Month, session: SessionDep, household_id: CurrentHouseholdId) -> WasteReportRead:
    """Waste report for a month: used vs thrown away, by category, the foods thrown away most and per week.
    Counts records, not amounts, since units differ between foods."""
    report, _ = await shopping.waste_report(SqlRecordRepository(session), household_id, month)
    return WasteReportRead(month=month, **asdict(report))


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
    w.writerow(["date", "outcome", "food", "category", "quantity", "unit", "reason"])
    for r in rows:
        w.writerow([r.at.date().isoformat(), "used" if r.kind == "consumed" else "thrown away", _cell(r.name), _cell(r.category or ""), r.quantity.normalize(), r.unit, _cell(r.reason or "")])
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
