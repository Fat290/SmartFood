import uuid

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.recognition.domain import rules
from app.modules.recognition.domain.entities import (
    Box,
    DetectedFood,
    Freshness,
    Opinion,
    Scan,
    ScanItem,
    ScanStatus,
    ScanSummary,
)
from app.modules.recognition.infrastructure.models import (
    AIDetection,
    AIModelVersion,
    AIScan,
    AssessmentCorrection,
    FreshnessAssessment,
)


def _opinion(name: str | None, freshness: str | None) -> Opinion | None:
    return Opinion(name, freshness) if name else None  # type: ignore[arg-type]  # CHECK keeps it to Freshness


class SqlScanRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, user_id: uuid.UUID, image_url: str) -> uuid.UUID:
        row = AIScan(user_id=user_id, image_url=image_url, scan_status="pending")
        self.session.add(row)
        await self.session.flush()
        return row.id

    async def set_status(self, scan_id: uuid.UUID, status: ScanStatus, error: str | None = None) -> None:
        await self.session.execute(update(AIScan).where(AIScan.id == scan_id).values(scan_status=status, error_message=error))

    async def model_version(self, name: str, task_type: str) -> uuid.UUID:
        """The ai_model_versions row for this model, created the first time it is used."""
        found = await self.session.scalar(
            select(AIModelVersion.id).where(AIModelVersion.name == name, AIModelVersion.version_tag == name)
        )
        if found:
            return found
        row = AIModelVersion(name=name, task_type=task_type, version_tag=name, is_active=True)
        self.session.add(row)
        await self.session.flush()
        return row.id

    async def save_results(self, scan_id: uuid.UUID, model_version_id: uuid.UUID, found: list[DetectedFood]) -> None:
        for item in found:
            detection = AIDetection(
                scan_id=scan_id,
                crop_image_url=None,  # set later, only for a corrected item and with consent_store_crops (UC14)
                bbox_x=item.box.x,
                bbox_y=item.box.y,
                bbox_width=item.box.width,
                bbox_height=item.box.height,
                detection_confidence=item.detection_confidence,
            )
            self.session.add(detection)
            await self.session.flush()
            self.session.add(
                FreshnessAssessment(
                    detection_id=detection.id,
                    predicted_food_name=item.name,
                    predicted_category=item.category,
                    food_confidence=item.food_confidence,
                    freshness_label=item.freshness,
                    freshness_confidence=item.freshness_confidence,
                    model_version_id=model_version_id,
                    state_source=item.state_source,
                    needs_confirmation=rules.needs_confirmation(item),
                    detector_food_name=item.detector.name if item.detector else None,
                    detector_freshness_label=item.detector.freshness if item.detector else None,
                    llm_food_name=item.llm.name if item.llm else None,
                    llm_freshness_label=item.llm.freshness if item.llm else None,
                    models_disagree=item.disagree,
                )
            )
        await self.session.execute(update(AIScan).where(AIScan.id == scan_id).values(model_version_id=model_version_id))
        await self.session.flush()

    async def get(self, user_id: uuid.UUID, scan_id: uuid.UUID) -> Scan | None:
        found = (
            await self.session.execute(
                select(AIScan, AIModelVersion.name)
                .outerjoin(AIModelVersion, AIScan.model_version_id == AIModelVersion.id)
                .where(AIScan.id == scan_id, AIScan.user_id == user_id)
            )
        ).first()
        if found is None:
            return None
        scan, model = found
        rows = (
            await self.session.execute(
                select(AIDetection, FreshnessAssessment)
                .join(FreshnessAssessment, FreshnessAssessment.detection_id == AIDetection.id)
                .where(AIDetection.scan_id == scan_id)
                .order_by(AIDetection.bbox_x)
            )
        ).all()
        items = [
            ScanItem(
                detection_id=d.id,
                assessment_id=a.id,
                box=Box(d.bbox_x, d.bbox_y, d.bbox_width, d.bbox_height),
                detection_confidence=d.detection_confidence,
                name=a.predicted_food_name,
                category=a.predicted_category,
                food_confidence=a.food_confidence,
                freshness=a.freshness_label,  # type: ignore[arg-type]  # CHECK keeps it to Freshness
                freshness_confidence=a.freshness_confidence,
                state_source=a.state_source,  # type: ignore[arg-type]  # CHECK keeps it to StateSource
                needs_confirmation=a.needs_confirmation,
                is_confirmed=a.is_confirmed,
                detector=_opinion(a.detector_food_name, a.detector_freshness_label),
                llm=_opinion(a.llm_food_name, a.llm_freshness_label),
                disagree=a.models_disagree,
            )
            for d, a in rows
        ]
        return Scan(
            id=scan.id,
            image_url=scan.image_url,
            status=scan.scan_status,  # type: ignore[arg-type]  # CHECK keeps it to ScanStatus
            error_message=scan.error_message,
            model=model,
            created_at=scan.created_at,
            items=items,
        )

    async def list(self, user_id: uuid.UUID, limit: int, offset: int = 0) -> list[ScanSummary]:
        """Most recent first."""
        counts = (
            select(AIDetection.scan_id, func.count().label("n")).group_by(AIDetection.scan_id).subquery()
        )
        rows = await self.session.execute(
            select(AIScan.id, AIScan.image_url, AIScan.scan_status, func.coalesce(counts.c.n, 0), AIScan.created_at)
            .outerjoin(counts, counts.c.scan_id == AIScan.id)
            .where(AIScan.user_id == user_id)
            .order_by(AIScan.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return [ScanSummary(id=i, image_url=u, status=st, item_count=n, created_at=c) for i, u, st, n, c in rows.all()]

    async def confirm(
        self,
        user_id: uuid.UUID,
        assessment_id: uuid.UUID,
        predicted: tuple[str, Freshness | None],
        reviewed: tuple[str, Freshness | None],
    ) -> bool:
        """Mark the assessment confirmed and log the change when the user corrected it (UC11). False when it already
        was: another request confirmed it after this one read the scan (the row lock makes the second one wait)."""
        done = await self.session.execute(
            update(FreshnessAssessment)
            .where(FreshnessAssessment.id == assessment_id, FreshnessAssessment.is_confirmed.is_(False))
            .values(is_confirmed=True)
        )
        if not done.rowcount:  # type: ignore[attr-defined]
            return False
        if rules.is_correction(*predicted, *reviewed):
            self.session.add(
                AssessmentCorrection(
                    assessment_id=assessment_id,
                    user_id=user_id,
                    old_food_name=predicted[0],
                    new_food_name=reviewed[0],
                    old_freshness_label=predicted[1],
                    new_freshness_label=reviewed[1],
                )
            )
        await self.session.flush()
        return True

    async def set_crop(self, detection_id: uuid.UUID, url: str) -> None:
        await self.session.execute(update(AIDetection).where(AIDetection.id == detection_id).values(crop_image_url=url))

    async def fail_unfinished(self, reason: str) -> int:
        result = await self.session.execute(
            update(AIScan).where(AIScan.scan_status.in_(("pending", "processing"))).values(scan_status="failed", error_message=reason)
        )
        return result.rowcount  # type: ignore[attr-defined]

    async def commit(self) -> None:
        await self.session.commit()

    async def rollback(self) -> None:
        await self.session.rollback()
