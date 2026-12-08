import builtins
import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Protocol

from app.modules.inventory.domain.entities import (
    Activity,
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
    async def list(self, household_id: uuid.UUID, limit: int = 100, offset: int = 0) -> builtins.list[ShoppingItem]:
        """Open items, then the bought ones (they stay until a scan stocks them or they are removed)."""
        ...

    async def get(self, household_id: uuid.UUID, item_id: uuid.UUID) -> ShoppingItem | None: ...

    async def find_open(self, household_id: uuid.UUID, name: str) -> builtins.list[ShoppingItem]:
        """The open items with this name, case-insensitive (more than one only when their units do not convert)."""
        ...

    async def category_of(self, household_id: uuid.UUID, name: str) -> str | None:
        """The aisle of a typed name: the catalogue food of that name, else the latest food of that name the household
        kept (a re-bought food is usually one that ran out)."""
        ...

    async def names(self, user_ids: set[uuid.UUID]) -> dict[uuid.UUID, str]:
        """Full names of these users, for who added what."""
        ...

    async def clear_bought(self, household_id: uuid.UUID, names: set[str]) -> None:
        """Take the bought items with these names (lower case) off the list."""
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

    async def activity(self, household_id: uuid.UUID, since: datetime) -> list[Activity]:
        """Foods put in, used, thrown away and put on the shopping list since `since`, newest first."""
        ...


class BarcodeCache(Protocol):
    async def get(self, code: str, fresh_since: datetime) -> BarcodeLookup | None: ...

    async def save(self, lookup: BarcodeLookup) -> None: ...

    async def commit(self) -> None: ...
