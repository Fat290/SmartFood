import builtins
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Protocol

from app.modules.inventory.domain.entities import (
    BarcodeLookup,
    CatalogItem,
    Category,
    Entry,
    EntryStatus,
    EventSource,
    Finished,
    Freshness,
    FreshnessEvent,
    Location,
    Outcome,
    OutcomeRow,
    ShoppingItem,
)


class StorageRepository(Protocol):
    async def list_tree(self, household_id: uuid.UUID) -> list[Location]: ...

    async def create_default(self, household_id: uuid.UUID) -> None: ...

    async def owns_section(self, household_id: uuid.UUID, section_id: uuid.UUID) -> bool: ...

    async def move_stock(self, source: uuid.UUID, target: uuid.UUID) -> None: ...


class CatalogRepository(Protocol):
    async def categories(self) -> list[Category]: ...

    async def items(self, freshness_supported: bool | None, category_id: uuid.UUID | None) -> list[CatalogItem]: ...

    async def get_item(self, item_id: uuid.UUID) -> CatalogItem | None: ...


class EntryRepository(Protocol):
    async def list(
        self, household_id: uuid.UUID, section_id: uuid.UUID | None, status: EntryStatus | None, query: str | None
    ) -> list[Entry]: ...

    async def get(self, household_id: uuid.UUID, entry_id: uuid.UUID, *, lock: bool = False) -> Entry | None: ...

    async def add(self, household_id: uuid.UUID, user_id: uuid.UUID, values: dict[str, Any]) -> uuid.UUID: ...

    async def update(self, entry_id: uuid.UUID, values: dict[str, Any]) -> None: ...

    async def delete(self, entry_id: uuid.UUID) -> None: ...

    async def add_outcome(
        self, kind: Outcome, user_id: uuid.UUID, entry_id: uuid.UUID, quantity: Decimal, unit: str, reason: str | None
    ) -> None: ...

    async def add_event(self, entry_id: uuid.UUID, user_id: uuid.UUID, state: Freshness, source: EventSource) -> None: ...

    async def history(self, entry_id: uuid.UUID) -> builtins.list[FreshnessEvent]:
        """Oldest first."""
        ...

    async def outcome_counts(self, household_id: uuid.UUID, since: date) -> dict[date, tuple[int, int]]:
        """Per day since `since`: (usage records, waste records)."""
        ...

    async def commit(self) -> None: ...


class ShoppingRepository(Protocol):
    async def list(self, household_id: uuid.UUID, done_since: datetime, limit: int = 100, offset: int = 0) -> builtins.list[ShoppingItem]:
        """Open items, then items ticked off since `done_since`."""
        ...

    async def get(self, household_id: uuid.UUID, item_id: uuid.UUID) -> ShoppingItem | None: ...

    async def find_open(self, household_id: uuid.UUID, name: str) -> ShoppingItem | None:
        """An open item with this name, case-insensitive."""
        ...

    async def add(self, household_id: uuid.UUID, user_id: uuid.UUID, values: dict[str, Any]) -> uuid.UUID: ...

    async def update(self, item_id: uuid.UUID, values: dict[str, Any]) -> None: ...

    async def delete(self, item_id: uuid.UUID) -> None: ...

    async def commit(self) -> None: ...


class RecordRepository(Protocol):
    """Usage and waste records read back for the shopping suggestions and the waste report."""

    async def outcome_rows(self, household_id: uuid.UUID, start: date, end: date) -> list[OutcomeRow]: ...

    async def finished_since(self, household_id: uuid.UUID, since: date) -> list[Finished]:
        """Entries used up or thrown away (no longer active) with a record since `since`."""
        ...


class BarcodeCache(Protocol):
    async def get(self, code: str, fresh_since: datetime) -> BarcodeLookup | None: ...

    async def save(self, lookup: BarcodeLookup) -> None: ...

    async def commit(self) -> None: ...
