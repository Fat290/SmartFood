import re
import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import case, delete, func, select, update
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.advisory.infrastructure.models import (
    ChatConversation,
    ChatMessage,
    ChatSummary,
    NutritionFood,
)


def _words(query: str) -> list[str]:
    """Search words of an English food name; a plural -s is dropped so "eggs" finds "Egg, whole, raw"."""
    return [w[:-1] if len(w) > 3 and w.endswith("s") else w for w in re.findall(r"[a-z0-9]+", query.lower())][:6]


class SqlAssistantRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    # FoodData Central ---------------------------------------------------------------------------------------------
    async def nutrition(self, query: str, k: int = 4) -> list[NutritionFood]:
        """Rows whose description holds every word of the query as a whole word (plural allowed), the ones that start
        with the first word first ("Bananas, raw" before "Peppers, banana"), then the shortest (the plain food)."""
        words = _words(query)
        if not words:
            return []
        # Words are [a-z0-9] only, so they are safe inside the regex; the values are still bound parameters
        conditions = [NutritionFood.description.op("~*")(rf"\m{w}(s|es)?\M") for w in words]
        starts = case((NutritionFood.description.op("~*")(rf"^{words[0]}(s|es)?\M"), 0), else_=1)
        rows = await self.session.scalars(
            select(NutritionFood).where(*conditions).order_by(starts, func.length(NutritionFood.description)).limit(k * 2)
        )
        seen: dict[str, NutritionFood] = {}
        for r in rows:  # Foundation and SR Legacy often hold the same food under the same name
            seen.setdefault(r.description.lower(), r)
        return list(seen.values())[:k]

    # Conversations ------------------------------------------------------------------------------------------------
    async def conversations(self, user_id: uuid.UUID, limit: int = 20, offset: int = 0) -> list[ChatConversation]:
        rows = await self.session.scalars(
            select(ChatConversation)
            .where(ChatConversation.user_id == user_id)
            .order_by(ChatConversation.updated_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(rows)

    async def conversation(self, user_id: uuid.UUID, conversation_id: uuid.UUID) -> ChatConversation | None:
        return await self.session.scalar(
            select(ChatConversation).where(
                ChatConversation.id == conversation_id,
                ChatConversation.user_id == user_id,
            )
        )

    async def create(self, user_id: uuid.UUID) -> ChatConversation:
        row = ChatConversation(user_id=user_id, title="")
        self.session.add(row)
        await self.session.flush()
        await self.session.refresh(row)
        return row

    async def delete(self, conversation_id: uuid.UUID) -> None:
        await self.session.execute(delete(ChatConversation).where(ChatConversation.id == conversation_id))

    async def messages(self, conversation_id: uuid.UUID, last: int | None = None) -> list[ChatMessage]:
        query = select(ChatMessage).where(ChatMessage.conversation_id == conversation_id).order_by(ChatMessage.created_at.desc(), ChatMessage.id)
        rows = list(await self.session.scalars(query.limit(last) if last else query))
        return rows[::-1]

    async def add_turn(
        self,
        conversation_id: uuid.UUID,
        question: str,
        reply: dict[str, Any],
        title: str | None,
        asked_at: datetime,
    ) -> ChatMessage:
        """The user's message and the checked reply, stored together once the reply is complete. Times come from
        Python: now() is the same for both rows inside one transaction, and the order would be lost."""
        self.session.add(
            ChatMessage(
                conversation_id=conversation_id,
                role="user",
                content=question,
                created_at=asked_at,
            )
        )
        answer = ChatMessage(
            conversation_id=conversation_id,
            role="assistant",
            created_at=datetime.now(UTC),
            **reply,
        )
        self.session.add(answer)
        values: dict[str, Any] = {"updated_at": func.now()}
        if title:
            values["title"] = title
        await self.session.execute(update(ChatConversation).where(ChatConversation.id == conversation_id).values(**values))
        await self.session.flush()
        await self.session.refresh(answer)
        return answer

    async def summary(self, conversation_id: uuid.UUID) -> tuple[str, int]:
        row = await self.session.get(ChatSummary, conversation_id)
        return (row.summary, row.covers) if row else ("", 0)

    async def save_summary(self, conversation_id: uuid.UUID, text: str, covers: int) -> None:
        values = {"summary": text, "covers": covers, "updated_at": datetime.now(UTC)}
        await self.session.execute(
            insert(ChatSummary)
            .values(conversation_id=conversation_id, **values)
            .on_conflict_do_update(index_elements=["conversation_id"], set_=values)
        )

    async def commit(self) -> None:
        await self.session.commit()
