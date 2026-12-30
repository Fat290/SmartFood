import uuid
from typing import Protocol

from app.modules.recognition.domain.entities import (
    DetectedFood,
    Freshness,
    Scan,
    ScanStatus,
    ScanSummary,
)


class ScanRepository(Protocol):
    async def create(self, user_id: uuid.UUID, image_url: str) -> uuid.UUID: ...

    async def set_status(self, scan_id: uuid.UUID, status: ScanStatus, error: str | None = None) -> None: ...

    async def model_version(self, name: str, task_type: str) -> uuid.UUID: ...

    async def save_results(self, scan_id: uuid.UUID, model_version_id: uuid.UUID, found: list[DetectedFood]) -> None: ...

    async def get(self, user_id: uuid.UUID, scan_id: uuid.UUID) -> Scan | None: ...

    async def list(self, user_id: uuid.UUID, limit: int, offset: int = 0) -> list[ScanSummary]: ...

    async def confirm(
        self,
        user_id: uuid.UUID,
        assessment_id: uuid.UUID,
        predicted: tuple[str, Freshness | None],
        reviewed: tuple[str, Freshness | None],
    ) -> bool: ...

    async def set_crop(self, detection_id: uuid.UUID, url: str) -> None: ...

    async def fail_unfinished(self, reason: str) -> int: ...

    async def commit(self) -> None: ...

    async def rollback(self) -> None: ...
