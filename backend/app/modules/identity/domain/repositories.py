import uuid
from datetime import datetime
from typing import Any, Protocol

from app.modules.identity.domain.body import BodyProfile
from app.modules.identity.domain.entities import (
    Household,
    HouseholdRole,
    Identity,
    Provider,
    UserAccount,
)
from app.modules.identity.domain.sessions import PendingSignup


class UserRepository(Protocol):
    async def get(self, user_id: uuid.UUID) -> UserAccount | None: ...

    async def get_by_email(self, email: str) -> UserAccount | None: ...

    async def add(self, full_name: str, email: str, household_id: uuid.UUID) -> UserAccount: ...

    async def update(self, user_id: uuid.UUID, values: dict[str, Any]) -> None: ...

    async def body(self, user_id: uuid.UUID) -> BodyProfile: ...

    async def set_body(self, user_id: uuid.UUID, body: BodyProfile) -> None:
        """Replaces everything; an empty one leaves nothing stored."""
        ...

    async def commit(self) -> None: ...


class IdentityRepository(Protocol):
    """The ways to sign in, and the password sign-ups waiting for their mailed code."""

    async def of_user(self, user_id: uuid.UUID) -> list[Identity]: ...

    async def find(self, provider: Provider, subject: str) -> Identity | None: ...

    async def add(
        self, user_id: uuid.UUID, provider: Provider, subject: str, email: str, verified: bool, password_hash: str | None = None
    ) -> None: ...

    async def update(self, identity_id: uuid.UUID, values: dict[str, Any]) -> None: ...

    async def delete(self, identity_id: uuid.UUID) -> None: ...

    async def set_pending(
        self, email: str, full_name: str, password_hash: str, code_hash: str, expires_at: datetime, user_id: uuid.UUID | None = None
    ) -> None:
        """Replaces an earlier sign-up with this email; user_id: a password added to that account instead."""
        ...

    async def get_pending(self, email: str) -> PendingSignup | None:
        """Locks the row, so two guesses of one code are judged one after the other."""
        ...

    async def count_pending_try(self, email: str) -> None: ...

    async def delete_pending(self, email: str) -> None: ...

    async def commit(self) -> None: ...


class HouseholdRepository(Protocol):
    async def create(self, name: str) -> uuid.UUID:
        """A new household with a fresh invite code."""
        ...

    async def get(self, household_id: uuid.UUID) -> Household | None: ...

    async def find_by_code(self, code: str) -> uuid.UUID | None: ...

    async def rename(self, household_id: uuid.UUID, name: str) -> None: ...

    async def regenerate_code(self, household_id: uuid.UUID) -> None:
        """Replace the invite code, so the old one stops working."""
        ...

    async def set_member(self, user_id: uuid.UUID, household_id: uuid.UUID, role: HouseholdRole) -> None: ...

    async def kitchen(self, household_id: uuid.UUID) -> dict[str, Any]:
        """Its tools and household size (KITCHEN_KEYS); household_size is the number of members until someone sets it."""
        ...

    async def update_kitchen(self, household_id: uuid.UUID, changes: dict[str, Any]) -> None: ...

    async def delete(self, household_id: uuid.UUID) -> None: ...


class AccountData(Protocol):
    """What deleting an account touches in the other contexts (same transaction, no commit)."""

    async def lock(self, household_id: uuid.UUID) -> None: ...

    async def photos(self, user_id: uuid.UUID) -> list[str]: ...

    async def hand_over(self, user_id: uuid.UUID) -> None:
        """Food they added to kitchens with other people goes to the owner there."""
        ...

    async def delete_user(self, user_id: uuid.UUID) -> None: ...
