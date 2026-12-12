import uuid
from collections.abc import AsyncIterable
from dataclasses import asdict
from datetime import UTC, date, datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Response, status
from fastapi.sse import EventSourceResponse

from app.core.config import settings
from app.core.db import SessionLocal
from app.core.deps import (
    CurrentHouseholdId,
    CurrentUserId,
    PageLimit,
    PageOffset,
    SessionDep,
)
from app.core.exceptions import NotFound
from app.core.rate_limit import Limit
from app.modules.advisory.application import assistant
from app.modules.advisory.infrastructure import ai, foodkeeper
from app.modules.advisory.infrastructure.assistant_ai import (
    get_assistant,
    system_prompt,
)
from app.modules.advisory.infrastructure.assistant_repository import (
    SqlAssistantRepository,
)
from app.modules.advisory.infrastructure.foodkeeper_retriever import FoodKeeperRetriever
from app.modules.advisory.infrastructure.models import ChatMessage
from app.modules.advisory.infrastructure.plan_repository import menu_of
from app.modules.advisory.infrastructure.repository import SqlAdvisoryRepository
from app.modules.advisory.interfaces.assistant_schemas import (
    ChatEvent,
    ConversationDetail,
    ConversationRead,
    MessageCreate,
    MessageRead,
)
from app.modules.identity.infrastructure.models import User
from app.modules.identity.interfaces.schemas import KitchenProfile
from app.modules.inventory.application import shopping as shopping_cases
from app.modules.inventory.infrastructure.repository import (
    SqlEntryRepository,
    SqlShoppingRepository,
)

router = APIRouter(prefix="/assistant", tags=["assistant"])
MESSAGES = Limit(
    settings.chat_daily_limit,
    24 * 3600,
    f"You have sent today's {settings.chat_daily_limit} messages; try again tomorrow",
)
SERVER_MESSAGES = Limit(
    settings.chat_server_daily_limit,
    24 * 3600,
    "The assistant has reached today's limit for everyone; try again tomorrow",
)


def _message(m: ChatMessage) -> MessageRead:
    return MessageRead.model_validate(m, from_attributes=True)


async def _owned(conversation_id: uuid.UUID, session: SessionDep, user_id: CurrentUserId) -> uuid.UUID:
    """A conversation of the caller's, checked before any streaming starts (a 404 cannot be sent mid-stream)."""
    if await SqlAssistantRepository(session).conversation(user_id, conversation_id) is None:
        raise NotFound("Conversation not found")
    return conversation_id


OwnedConversation = Annotated[uuid.UUID, Depends(_owned)]


async def _quota(user_id: CurrentUserId) -> None:
    MESSAGES.hit(str(user_id))
    SERVER_MESSAGES.hit("all")  # after the user's own limit, so one user's spam does not use up everyone's


@router.get("/conversations", response_model=list[ConversationRead])
async def list_conversations(
    session: SessionDep,
    user_id: CurrentUserId,
    limit: PageLimit = 20,
    offset: PageOffset = 0,
) -> list[ConversationRead]:
    """The caller's conversations with the kitchen assistant, newest first (private, not shared with the household)."""
    rows = await SqlAssistantRepository(session).conversations(user_id, limit, offset)
    return [ConversationRead.model_validate(c) for c in rows]


@router.post(
    "/conversations",
    response_model=ConversationRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_conversation(session: SessionDep, user_id: CurrentUserId) -> ConversationRead:
    chats = SqlAssistantRepository(session)
    row = await chats.create(user_id)
    await chats.commit()
    return ConversationRead.model_validate(row)


@router.get("/conversations/{conversation_id}", response_model=ConversationDetail)
async def get_conversation(conversation_id: OwnedConversation, session: SessionDep, user_id: CurrentUserId) -> ConversationDetail:
    chats = SqlAssistantRepository(session)
    row = await chats.conversation(user_id, conversation_id)
    assert row is not None  # _owned checked it
    messages = [_message(m) for m in await chats.messages(conversation_id)]
    return ConversationDetail(id=row.id, title=row.title, updated_at=row.updated_at, messages=messages)


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(conversation_id: OwnedConversation, session: SessionDep) -> Response:
    chats = SqlAssistantRepository(session)
    await chats.delete(conversation_id)
    await chats.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post(
    "/conversations/{conversation_id}/messages",
    response_class=EventSourceResponse,
    dependencies=[Depends(_quota)],
)
async def send_message(
    conversation_id: OwnedConversation,
    body: MessageCreate,
    user_id: CurrentUserId,
    household_id: CurrentHouseholdId,
) -> AsyncIterable[ChatEvent]:
    """Ask the kitchen assistant. Server-sent events: `delta` text as it is written, `tool` while it looks something
    up (kitchen, USDA FoodKeeper, USDA FoodData Central, recipes), then `done` with the reply as stored (sentences
    with an uncited storage time or nutrient amount removed), or `error`. At most CHAT_DAILY_LIMIT messages a day."""
    model = get_assistant()
    if model is None:
        yield ChatEvent(type="error", detail="The assistant needs GEMINI_API_KEY on the server")
        return
    asked_at = datetime.now(UTC)
    today = date.today()
    # A session of its own: the stream outlives the request's dependencies
    async with SessionLocal() as session:
        chats, entries = SqlAssistantRepository(session), SqlEntryRepository(session)
        user = await session.get(User, user_id)
        profile = KitchenProfile.model_validate(user.kitchen_profile if user else {}).model_dump()
        conversation = await chats.conversation(user_id, conversation_id)

        async def shopping_names() -> list[str]:
            items = await shopping_cases.list_items(SqlShoppingRepository(session), household_id)
            return [i.name for i in items if not i.is_done]

        advisory, embedder = SqlAdvisoryRepository(session), ai.get_embedder()
        toolbox = assistant.Toolbox(
            entries=entries, advisory=advisory, nutrition_search=chats, shopping_list=shopping_names,
            records=foodkeeper.records(), embedder=embedder, household_id=household_id, today=today, profile=profile,
            retriever=FoodKeeperRetriever(advisory=advisory, embedder=embedder) if embedder else None,
            menu=await menu_of(session, household_id),
        )  # fmt: skip
        # The last RECENT messages verbatim, the older ones as their summary
        history = assistant.history_of(await chats.messages(conversation_id, assistant.RECENT))
        summary, _ = await chats.summary(conversation_id)
        system = system_prompt(assistant.profile_text(profile), today)
        async for event in assistant.answer(model, toolbox, system, history, body.text, summary):
            if isinstance(event, assistant.Done):
                title = None if conversation and conversation.title else assistant.title_of(body.text)
                reply: dict[str, Any] = {
                    "content": event.reply.text,
                    "sources": [{"index": i, **asdict(s)} for i, s in enumerate(event.reply.sources, 1)],
                    "actions": event.actions,
                    "notices": event.notices,
                }
                stored = await chats.add_turn(conversation_id, body.text, reply, title, asked_at)
                await chats.commit()
                yield ChatEvent(
                    type="done",
                    message=_message(stored),
                    title=title or (conversation.title if conversation else ""),
                    removed=event.reply.removed,
                )
                # After `done`, so the user never waits for it: fold what left the window into the summary
                await assistant.refresh_summary(model, chats, conversation_id)
            else:
                kind, value = event
                yield ChatEvent(
                    type=kind,
                    **{{"delta": "text", "tool": "tool", "error": "detail"}[kind]: value},
                )  # type: ignore[arg-type]
