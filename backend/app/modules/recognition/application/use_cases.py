import asyncio
import logging
import uuid
from collections.abc import Awaitable
from datetime import date
from decimal import Decimal

from app.core.config import settings
from app.core.exceptions import Conflict, InvalidInput, NotFound
from app.core.gemini import is_overloaded, is_rate_limited
from app.modules.inventory.application.use_cases import NewEntry, create_entry
from app.modules.inventory.domain.entities import Entry
from app.modules.inventory.domain.repositories import (
    CatalogRepository,
    EntryRepository,
    StorageRepository,
)
from app.modules.recognition.domain import rules
from app.modules.recognition.domain.entities import (
    Box,
    DetectedFood,
    ReviewedItem,
    Scan,
    ScanSummary,
)
from app.modules.recognition.domain.ports import ImageStorage, VisionInference
from app.modules.recognition.domain.repositories import ScanRepository

log = logging.getLogger(__name__)

# At most INFERENCE_CONCURRENCY analyses at once: later scans queue here instead of all loading the model (or the
# model server) at the same time; each gets INFERENCE_TIMEOUT_SECONDS once it is its turn
_SLOTS = asyncio.Semaphore(settings.inference_concurrency)


async def start_scan(scans: ScanRepository, storage: ImageStorage, user_id: uuid.UUID, image: bytes, mime_type: str) -> uuid.UUID:
    """Store the (already EXIF-stripped) photo and open a pending scan. The analysis (`analyse`) runs meanwhile."""
    url = await storage.save(image, f"{uuid.uuid4().hex}.jpg", mime_type)
    scan_id = await scans.create(user_id, url)
    await scans.commit()
    return scan_id


async def analyse(inference: VisionInference, image: bytes) -> list[DetectedFood]:
    async with _SLOTS:
        return await asyncio.wait_for(inference.analyse(image), timeout=settings.inference_timeout_seconds)


async def run_scan(scans: ScanRepository, inference: VisionInference, scan_id: uuid.UUID, analysis: Awaitable[list[DetectedFood]]) -> None:
    """Background job: pending -> processing -> done (with detections and assessments) or failed (with a reason)."""
    await scans.set_status(scan_id, "processing")
    await scans.commit()
    try:
        found = await analysis
        version = await scans.model_version(inference.model, inference.task_type)
        await scans.save_results(scan_id, version, found)
        await scans.set_status(scan_id, "done")
        await scans.commit()
    except Exception as exc:  # any model, network or storing failure ends the job as `failed`, never stuck in processing
        log.exception("Scan %s failed in %s", scan_id, inference.model)
        await scans.rollback()  # drops results stored halfway
        reason = (
            "The AI model has reached its usage limit. Try again later, or add billing to the Gemini key"
            if is_rate_limited(exc)
            else "The AI model is overloaded right now. Try again in a minute"
            if is_overloaded(exc)
            else "The analysis took too long. Try again, or with a smaller photo"
            if isinstance(exc, TimeoutError)
            else f"The model could not read this photo ({type(exc).__name__}). Try again"
        )
        await scans.set_status(scan_id, "failed", reason)
        await scans.commit()


INTERRUPTED = "The server restarted during the analysis. Try again"


async def fail_interrupted(scans: ScanRepository) -> int:
    """At start-up: a scan still pending or processing lost its job with the old process (a deploy, a reload), so it
    would wait forever. One backend process only (as `core/events.py`): with several, this would fail live jobs."""
    count = await scans.fail_unfinished(INTERRUPTED)
    await scans.commit()
    return count


async def get_scan(scans: ScanRepository, user_id: uuid.UUID, scan_id: uuid.UUID) -> Scan:
    scan = await scans.get(user_id, scan_id)
    if scan is None:
        raise NotFound("Scan not found")
    return scan


async def list_scans(scans: ScanRepository, user_id: uuid.UUID, limit: int = 20, offset: int = 0) -> list[ScanSummary]:
    return await scans.list(user_id, limit, offset)


async def store_crops(scans: ScanRepository, storage: ImageStorage, crops: list[tuple[uuid.UUID, bytes]]) -> None:
    """UC14, background job, only for users who consented: keep the crop of each corrected item for retraining."""
    for detection_id, jpeg in crops:
        url = await storage.save(jpeg, f"{detection_id.hex}.jpg", "image/jpeg", folder="crops")
        await scans.set_crop(detection_id, url)
    await scans.commit()


async def confirm_scan(
    scans: ScanRepository,
    entries: EntryRepository,
    storage: StorageRepository,
    catalog: CatalogRepository,
    household_id: uuid.UUID,
    user_id: uuid.UUID,
    scan_id: uuid.UUID,
    reviewed: list[ReviewedItem],
) -> tuple[list[Entry], list[tuple[uuid.UUID, Box]]]:
    """Store what the user approved, in one transaction. Each AI item is marked confirmed (human-in-the-loop) and a
    changed name or state is logged as a correction (UC11). Spoiled food is never stored (rule 1: advise discard).
    Returns the new entries and the (detection, box) of every corrected item, for the UC14 crops."""
    scan = await get_scan(scans, user_id, scan_id)
    if scan.status != "done":
        raise InvalidInput(f"The scan is {scan.status}; wait until it is done")
    if not reviewed:
        raise InvalidInput("Nothing to store")
    predicted = {item.assessment_id: item for item in scan.items}
    created = []
    corrected: list[tuple[uuid.UUID, Box]] = []
    seen: set[uuid.UUID] = set()  # one detection in two rows of the same request would be stored twice
    for item in reviewed:
        if item.freshness == "Rotten":
            raise InvalidInput(f"{item.name} is spoiled: discard it, do not store it")
        if item.merged_assessment_ids and item.assessment_id is None:
            raise InvalidInput("Merged detections need the row's own detection")
        for assessment_id in [item.assessment_id, *item.merged_assessment_ids] if item.assessment_id else []:
            ai = predicted.get(assessment_id)
            if ai is None:
                raise NotFound("That detection is not part of this scan")
            if ai.is_confirmed or assessment_id in seen:
                raise Conflict(f"{ai.name} from this scan is already stored")
            seen.add(assessment_id)
            if not await scans.confirm(user_id, ai.assessment_id, (ai.name, ai.freshness), (item.name, item.freshness)):
                raise Conflict(f"{ai.name} from this scan is already stored")  # a second tap, or another tab, came first
            if rules.is_correction(ai.name, ai.freshness, item.name, item.freshness):
                corrected.append((ai.detection_id, ai.box))
        created.append(await create_entry(entries, storage, catalog, household_id, user_id, _new_entry(item, scan.image_url), commit=False))
    await scans.commit()
    return created, corrected


def _new_entry(item: ReviewedItem, image_url: str | None) -> NewEntry:
    return NewEntry(
        storage_section_id=item.storage_section_id,
        quantity=Decimal(str(item.quantity)),
        food_item_id=item.food_item_id,
        custom_name=None if item.food_item_id else item.name,
        custom_category=item.category,
        unit=item.unit,
        expiry_date=date.fromisoformat(item.expiry_date) if item.expiry_date else None,
        freshness_state=item.freshness,
        image_url=image_url,
        source_assessment_id=item.assessment_id,
    )


async def store_by_hand(
    entries: EntryRepository,
    storage: StorageRepository,
    catalog: CatalogRepository,
    household_id: uuid.UUID,
    user_id: uuid.UUID,
    typed: list[ReviewedItem],
) -> list[Entry]:
    """Items the user typed in the shopping tab without a photo, stored in one transaction. They have no detection
    and, like scanned items, no state (user decision 2026-12-19): the freshness tab judges, the user sets it later."""
    if not typed:
        raise InvalidInput("Nothing to store")
    if any(i.assessment_id or i.merged_assessment_ids for i in typed):
        raise InvalidInput("An item typed by hand has no detection")
    if any(i.freshness for i in typed):
        raise InvalidInput("An item typed by hand has no state")
    created = [
        await create_entry(entries, storage, catalog, household_id, user_id, _new_entry(i, None), commit=False) for i in typed
    ]
    await entries.commit()
    return created
