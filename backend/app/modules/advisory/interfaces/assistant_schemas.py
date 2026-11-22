import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class ConversationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID = Field(..., description="Conversation id")
    title: str = Field(..., description="From the first question; empty until then")
    updated_at: datetime = Field(..., description="Last message time; the list is newest first")


class SourceRead(BaseModel):
    index: int = Field(..., description="Number cited in the reply, e.g. [1]")
    kind: Literal["foodkeeper", "nutrition", "kitchen", "shopping", "recipes"] = Field(
        ..., description="USDA FoodKeeper record, USDA FoodData Central food, the user's kitchen or shopping list, the app's recipes"
    )
    ref: str = Field(..., description="foodkeeper:<id>, fdc:<id>, kitchen, shopping or recipes")
    title: str = Field(..., description="Record or food name")
    content: str = Field(..., description="The source text the reply was written from")


class ProfileChanges(BaseModel):
    allergies: list[str] = Field(default_factory=list)
    diet: list[str] = Field(default_factory=list)
    goals: list[str] = Field(default_factory=list)


class ActionRead(BaseModel):
    """Something the assistant proposes; the app shows a button and only the user's tap writes anything."""

    type: Literal["shopping", "profile"] = Field(..., description="Add to the shopping list, or save to the nutrition profile")
    items: list[str] = Field(default_factory=list, description="shopping: food names to add")
    changes: ProfileChanges | None = Field(None, description="profile: values to add to the kitchen profile")


class NoticeRead(BaseModel):
    """Fixed food-safety notice (rule 1), shown by the app in its own words; never written by the model."""

    food: str = Field(..., description="Food name as stored")
    state: Literal["Rotten"] = Field(..., description="Spoiled: advise discard")


class MessageRead(BaseModel):
    id: uuid.UUID = Field(..., description="Message id")
    role: Literal["user", "assistant"] = Field(..., description="Who wrote it")
    content: str = Field(..., description="Text; an assistant reply cites its sources as [n]")
    # Required (always stored, [] for a user message), so the generated TypeScript types are not optional
    sources: list[SourceRead] = Field(..., description="Cited sources of an assistant reply")
    actions: list[ActionRead] = Field(..., description="Proposed actions of an assistant reply")
    notices: list[NoticeRead] = Field(..., description="Fixed food-safety notices")
    created_at: datetime = Field(..., description="When it was written")


class ConversationDetail(ConversationRead):
    messages: list[MessageRead] = Field(..., description="Oldest first")


class MessageCreate(BaseModel):
    text: str = Field(..., min_length=3, max_length=500, description="The user's message, 3-500 characters")


class ChatEvent(BaseModel):
    """One server-sent event of a reply: text as it is written, a tool the model is using, the stored reply (its text
    may be shorter than the streamed one: uncited figures are removed), or an error."""

    type: Literal["delta", "tool", "done", "error"] = Field(..., description="Event kind")
    text: str | None = Field(None, description="delta: the next piece of text")
    tool: str | None = Field(None, description="tool: get_kitchen, lookup_storage, lookup_nutrition, suggest_recipes, ...")
    message: MessageRead | None = Field(None, description="done: the reply as stored")
    title: str | None = Field(None, description="done: the conversation title")
    removed: int | None = Field(None, description="done: sentences removed for an uncited figure")
    detail: str | None = Field(None, description="error: what went wrong")
