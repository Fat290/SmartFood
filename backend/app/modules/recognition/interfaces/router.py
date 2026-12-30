import asyncio
import uuid
from dataclasses import asdict, replace
from datetime import date
from typing import Annotated

import httpx
from fastapi import (
    APIRouter,
    BackgroundTasks,
    File,
    Form,
    Header,
    Query,
    UploadFile,
    status,
)

from app.core import events
from app.core.config import settings
from app.core.db import SessionLocal
from app.core.deps import (
    CurrentHouseholdId,
    CurrentUserId,
    PageLimit,
    PageOffset,
    SessionDep,
)
from app.core.exceptions import InvalidInput, PayloadTooLarge
from app.core.messages_vi import translate
from app.core.rate_limit import AI_CALLS, Limit, check_all, spend
from app.modules.advisory.application.use_cases import calculate_predictions
from app.modules.advisory.domain.shelf_life import (
    find_foods,
    match_record,
    suggest_zone,
    zone_advice,
)
from app.modules.advisory.infrastructure import foodkeeper
from app.modules.advisory.infrastructure.ai import get_embedder
from app.modules.advisory.infrastructure.repository import SqlAdvisoryRepository
from app.modules.advisory.infrastructure.scheduler import remind_now
from app.modules.advisory.interfaces.schemas import ZoneAdviceRead
from app.modules.identity.infrastructure.models import User
from app.modules.inventory.application import shopping
from app.modules.inventory.domain.entities import CatalogItem, Entry
from app.modules.inventory.domain.rules import ADVICE
from app.modules.inventory.infrastructure.repository import (
    SqlCatalogRepository,
    SqlEntryRepository,
    SqlShoppingRepository,
    SqlStorageRepository,
)
from app.modules.inventory.interfaces.router import entry_read
from app.modules.recognition.application import use_cases
from app.modules.recognition.domain import freshness
from app.modules.recognition.domain.entities import (
    Box,
    DetectedFood,
    ReviewedItem,
    Scan,
)
from app.modules.recognition.domain.ports import VisionInference
from app.modules.recognition.infrastructure import ai, storage
from app.modules.recognition.infrastructure.images import clean_image, crop, framed
from app.modules.recognition.infrastructure.repository import SqlScanRepository
from app.modules.recognition.interfaces.schemas import (
    BoxRead,
    ConfirmRequest,
    ConfirmResponse,
    FoodSuggestionRead,
    FreshnessCheckRead,
    FreshnessFoodsRead,
    ScanItemRead,
    ScanRead,
    ScanSummaryRead,
    StateProbabilityRead,
)

router = APIRouter(prefix="/vision", tags=["vision"])
SCANS = Limit(settings.scan_daily_limit, 24 * 3600, f"You have used today's {settings.scan_daily_limit} scans; try again tomorrow")
SERVER_SCANS = Limit(settings.scan_server_daily_limit, 24 * 3600, "The app has used today's scans for everyone; try again tomorrow")
# Freshness checks decoding and judging at once, on this server's CPU: the rest wait their turn instead of all
# competing for it (no daily quota, user decision 2026-12-15; the heavy per-minute bucket would cut off frame drags)
_CHECKS = asyncio.Semaphore(settings.inference_concurrency)


def _match(name: str, catalog: list[CatalogItem]) -> CatalogItem | None:
    """Catalogue food for a predicted name: exact, or the singular of a plural ('Tomatoes' -> 'Tomato')."""
    key = name.strip().lower()
    key = {"bitter gourd": "bitter melon"}.get(key, key)  # two names of the same food; the catalogue has the second
    for candidate in (key, key.removesuffix("es"), key.removesuffix("s")):
        for item in catalog:
            if item.name.lower() == candidate:
                return item
    return None


async def _photo(file: UploadFile) -> bytes:
    """The uploaded photo, EXIF-free. The body limit middleware already stopped any request much over 10 MB."""
    data = await file.read(settings.scan_max_bytes + 1)
    if len(data) > settings.scan_max_bytes:
        raise PayloadTooLarge("The photo is larger than 10 MB")
    return (await asyncio.to_thread(clean_image, data))[0]  # seconds of CPU: off the event loop


async def _read(session: SessionDep, scan: Scan) -> ScanRead:
    catalog = await SqlCatalogRepository(session).items(None, None)
    records = list(foodkeeper.records()) if scan.items else []
    today = date.today()
    items = []
    for i in scan.items:
        known = _match(i.name, catalog)
        # Bought today; the date is as if fresh, the review screen hides it for Semi-Fresh and Rotten (rule 1)
        zones = zone_advice(
            freshness=None, zone="Fridge", purchase_date=today, today=today,
            record=match_record(i.name, records) if records else None,
            catalog_days=known.default_shelf_life_days if known else None,
        )  # fmt: skip
        items.append(
            ScanItemRead(
                **{k: v for k, v in asdict(i).items() if k != "box"},
                box=BoxRead.model_validate(asdict(i.box)),
                advice=ADVICE[i.freshness] if i.freshness else None,
                food_item_id=known.id if known else None,
                freshness_supported=known.freshness_supported if known else False,
                default_unit=known.default_unit if known else None,
                suggested_zone=suggest_zone(zones),
                storage=[ZoneAdviceRead.model_validate(asdict(z)) for z in zones],
            )
        )
    return ScanRead(**{k: v for k, v in asdict(scan).items() if k != "items"}, items=items)


async def _run(scan_id: uuid.UUID, inference: VisionInference, analysis: asyncio.Task[list[DetectedFood]]) -> None:
    # After the response: a session of its own, the request's one is closed by then
    async with SessionLocal() as session:
        await use_cases.run_scan(SqlScanRepository(session), inference, scan_id, analysis)


async def _keep_crops(scan_id: uuid.UUID, user_id: uuid.UUID, corrected: list[tuple[uuid.UUID, Box]]) -> None:
    # After the response, with a session of its own. The photo is fetched back from where it was stored
    async with SessionLocal() as session:
        scans = SqlScanRepository(session)
        scan = await use_cases.get_scan(scans, user_id, scan_id)
        async with httpx.AsyncClient(timeout=30) as http:
            photo = (await http.get(scan.image_url)).raise_for_status().content
        crops = [(detection_id, await asyncio.to_thread(crop, photo, box)) for detection_id, box in corrected]
        await use_cases.store_crops(scans, storage.get_storage(), crops)


@router.post("/scans", response_model=ScanRead, status_code=status.HTTP_202_ACCEPTED)
async def create_scan(
    file: Annotated[UploadFile, File(description="Photo of the food, JPEG, PNG or WebP, at most 10 MB")],
    background: BackgroundTasks,
    session: SessionDep,
    user_id: CurrentUserId,
) -> ScanRead:
    """Upload a photo. EXIF is stripped before it is stored or sent to the model; the analysis runs in the background,
    so poll GET /vision/scans/{id} until status is done or failed. At most SCAN_DAILY_LIMIT scans per user a day."""
    uses = ((SCANS, str(user_id), 1), (SERVER_SCANS, "all", 1), (AI_CALLS, "all", 1))
    check_all(*uses)  # refused before seconds of decoding
    image = await _photo(file)
    spend(*uses)  # a file that is not a photo used up no scan
    scans = SqlScanRepository(session)
    inference = ai.get_inference()
    analysis = asyncio.create_task(use_cases.analyse(inference, image))  # does not wait for the photo's upload
    try:
        scan_id = await use_cases.start_scan(scans, storage.get_storage(), user_id, image, "image/jpeg")
    except BaseException:
        analysis.cancel()
        raise
    background.add_task(_run, scan_id, inference, analysis)
    return await _read(session, await use_cases.get_scan(scans, user_id, scan_id))


@router.get("/scans", response_model=list[ScanSummaryRead])
async def list_scans(
    session: SessionDep,
    user_id: CurrentUserId,
    limit: PageLimit = 20,
    offset: PageOffset = 0,
) -> list[ScanSummaryRead]:
    """Scan history, most recent first."""
    found = await use_cases.list_scans(SqlScanRepository(session), user_id, limit, offset)
    return [ScanSummaryRead.model_validate(asdict(s)) for s in found]


@router.get("/scans/{scan_id}", response_model=ScanRead)
async def get_scan(
    scan_id: uuid.UUID, session: SessionDep, user_id: CurrentUserId, accept_language: Annotated[str, Header()] = ""
) -> ScanRead:
    """One scan with its detections, once done; a failed one with its reason in the app's language."""
    scan = await use_cases.get_scan(SqlScanRepository(session), user_id, scan_id)
    if scan.error_message:
        scan = replace(scan, error_message=translate(scan.error_message, accept_language))
    return await _read(session, scan)


@router.post("/scans/{scan_id}/confirm", response_model=ConfirmResponse, status_code=status.HTTP_201_CREATED)
async def confirm_scan(
    scan_id: uuid.UUID,
    body: ConfirmRequest,
    background: BackgroundTasks,
    session: SessionDep,
    household_id: CurrentHouseholdId,
    user_id: CurrentUserId,
) -> ConfirmResponse:
    """Store the items the user reviewed: each becomes an inventory entry linked to its assessment, and every
    changed name or state is logged as a correction (UC11). Spoiled items are refused. With the user's consent
    (UC14) the crop of each corrected item is kept for retraining, after the response."""
    reviewed = [
        ReviewedItem(**{**i.model_dump(), "expiry_date": i.expiry_date.isoformat() if i.expiry_date else None}) for i in body.items
    ]
    entries, corrected = await use_cases.confirm_scan(
        SqlScanRepository(session),
        SqlEntryRepository(session),
        SqlStorageRepository(session),
        SqlCatalogRepository(session),
        household_id,
        user_id,
        scan_id,
        reviewed,
    )
    await _after_store(session, background, household_id, user_id, entries, body)
    events.publish(household_id, user_id, "stock", "scanned", count=len(entries))
    user = await session.get(User, user_id)
    if corrected and user is not None and user.consent_store_crops:
        background.add_task(_keep_crops, scan_id, user_id, corrected)
    return await _stored(session, household_id, entries)


@router.post("/by-hand", response_model=ConfirmResponse, status_code=status.HTTP_201_CREATED)
async def store_by_hand(
    body: ConfirmRequest,
    background: BackgroundTasks,
    session: SessionDep,
    household_id: CurrentHouseholdId,
    user_id: CurrentUserId,
) -> ConfirmResponse:
    """The shopping tab without a photo: the items the user typed one by one (no detection, no state), stored like a
    reviewed scan: dates from FoodKeeper where the user gave none, Bought items leave the list, reminders."""
    reviewed = [ReviewedItem(**{**i.model_dump(), "expiry_date": i.expiry_date.isoformat() if i.expiry_date else None}) for i in body.items]
    entries = await use_cases.store_by_hand(
        SqlEntryRepository(session), SqlStorageRepository(session), SqlCatalogRepository(session), household_id, user_id, reviewed
    )
    await _after_store(session, background, household_id, user_id, entries, body)
    events.publish(household_id, user_id, "stock", "added", ", ".join(e.name for e in entries))
    return await _stored(session, household_id, entries)


@router.get("/foods", response_model=list[FoodSuggestionRead])
async def find_food_names(
    session: SessionDep,
    _: CurrentUserId,
    q: Annotated[str, Query(min_length=1, max_length=100, description="What the user typed so far; under 2 letters gives nothing")],
) -> list[FoodSuggestionRead]:
    """Names to offer while the user types a food by hand: catalogue foods, Vietnamese names and USDA FoodKeeper
    titles containing the text, each with FoodKeeper's date per zone for food bought today."""
    catalog = await SqlCatalogRepository(session).items(None, None)
    today = date.today()
    out = []
    for name, record in find_foods(q, [c.name for c in catalog], list(foodkeeper.records())):
        known = _match(name, catalog)
        zones = zone_advice(
            freshness=None, zone="Fridge", purchase_date=today, today=today, record=record,
            catalog_days=known.default_shelf_life_days if known else None,
        )  # fmt: skip
        out.append(
            FoodSuggestionRead(
                name=name,
                food_item_id=known.id if known else None,
                category=known.category_name if known else None,
                default_unit=known.default_unit if known else None,
                suggested_zone=suggest_zone(zones),
                storage=[ZoneAdviceRead.model_validate(asdict(z)) for z in zones],
            )
        )
    return out


async def _after_store(
    session: SessionDep,
    background: BackgroundTasks,
    household_id: uuid.UUID,
    user_id: uuid.UUID,
    entries: list[Entry],
    body: ConfirmRequest,
) -> None:
    """What follows storing reviewed or typed items: they leave the shared list's Bought items, FoodKeeper dates, reminders."""
    # A scan of the shopping (2026-11-27): what it stocked leaves the shared list's Bought items
    await shopping.clear_bought(SqlShoppingRepository(session), household_id, {e.name for e in entries})
    # Shelf life for what was just stored; FoodKeeper's date replaces the catalogue default where the user gave none
    no_date = {e.id for e, i in zip(entries, body.items, strict=True) if i.expiry_date is None}
    await calculate_predictions(
        SqlAdvisoryRepository(session),
        SqlEntryRepository(session),
        SqlCatalogRepository(session),
        foodkeeper.records(),
        household_id,
        date.today(),
        [e.id for e in entries],
        no_date,
        embedder=get_embedder(),
    )
    background.add_task(remind_now, household_id, user_id, [e.id for e in entries])  # with the dates just worked out


async def _stored(session: SessionDep, household_id: uuid.UUID, entries: list[Entry]) -> ConfirmResponse:
    """The new entries as stored, with the dates worked out after they were created."""
    stored = {e.id: e for e in await SqlEntryRepository(session).list(household_id, None, "active", None)}
    return ConfirmResponse(entries=[entry_read(stored.get(e.id, e)) for e in entries])


@router.get("/freshness/foods", response_model=FreshnessFoodsRead)
async def list_freshness_foods(
    _: CurrentUserId,
    group: Annotated[freshness.Group, Query(description="Food group of the tab: produce, or meat")] = "produce",
) -> FreshnessFoodsRead:
    """Foods the group's freshness model on this server names, and the states it tells apart; none without a model."""
    model = ai.get_classifier(group)
    foods = [f for f in model.foods if freshness.shown(group, f)] if model else []
    return FreshnessFoodsRead(foods=foods, states=model.states if model else [], guide=freshness.GUIDE, smallest=freshness.SMALLEST)


@router.post("/freshness", response_model=FreshnessCheckRead)
async def check_freshness(
    file: Annotated[UploadFile, File(description="Photo of one piece of produce or meat, JPEG, PNG or WebP, at most 10 MB")],
    _: CurrentUserId,
    group: Annotated[freshness.Group, Form(description="Food group of the tab: produce, or meat (a fish is Other there)")] = "produce",
    x: Annotated[float, Form(ge=0, le=1, description="Centre of the judged square, share of the photo's width")] = 0.5,
    y: Annotated[float, Form(ge=0, le=1, description="Centre of the judged square, share of the photo's height")] = 0.5,
    width: Annotated[float | None, Form(gt=0, le=1, description="Width of the judged frame, share of the photo's width")] = None,
    height: Annotated[float | None, Form(gt=0, le=1, description="Height of the judged frame, share of the photo's height")] = None,
) -> FreshnessCheckRead:
    """The freshness tab: one model names the food and judges a frame of the photo: a square of `guide` of its
    shorter side until the user drags its corners or edges (`width`, `height`, each side at least `smallest` of the
    shorter side), in the middle or where the user tapped (x, y), kept inside the photo. A food it does not know (other) gets no state.
    Nothing is stored. Under 0.7 sure there is no state and the user judges (rule 1). No daily quota (user decision
    2026-12-15): it runs on this server's CPU; only the per-IP default rate limit applies."""
    model = ai.get_classifier(group)
    if model is None:
        raise InvalidInput(f"No freshness model for {group} on this server")
    async with _CHECKS:
        image = await _photo(file)
        food, food_confidence, probabilities = await asyncio.to_thread(lambda: model.classify(framed(image, freshness.GUIDE, x, y, width, height, freshness.SMALLEST)))
    check = freshness.judge(freshness.shown(group, food), food_confidence, probabilities, model.version)
    return FreshnessCheckRead(
        food=check.food,
        food_confidence=check.food_confidence,
        freshness=check.freshness,
        confidence=check.confidence,
        probabilities=[StateProbabilityRead(state=s, probability=p) for s, p in check.probabilities.items()],
        advice=ADVICE[check.freshness] if check.freshness else None,
        model=check.model,
    )
