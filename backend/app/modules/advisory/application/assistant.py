"""Kitchen assistant (UC6 rebuilt 2026-11-21; the agent runs on LangChain + LangGraph since 2026-12-01): a chat that
answers food storage, nutrition, cooking and kitchen questions. The model calls the tools below for facts; every figure
it states must cite a tool source (guardrail in domain/assistant.py). It never writes data: profile and shopping
changes are proposals the user confirms in the app.

One reply: the user's kitchen is looked up first and put in the prompt (one model round fewer, and the assistant always
knows what is in the fridge); the conversation goes in as a summary of the older turns plus the last RECENT messages;
the agent may call tools for a few rounds; the guardrail checks the finished text."""

import logging
import re
import uuid
from collections.abc import AsyncGenerator, AsyncIterator, Awaitable, Callable
from dataclasses import dataclass, field, replace
from datetime import date
from typing import Any, Protocol

from app.core.gemini import is_overloaded, is_rate_limited
from app.modules.advisory.application.use_cases import (
    AdvisoryRepository,
    browse_recipes,
)
from app.modules.advisory.domain import assistant as guard
from app.modules.advisory.domain.assistant import Cited, Reply
from app.modules.advisory.domain.rag import MIN_SIMILARITY, Embedder, kitchen_line
from app.modules.advisory.domain.shelf_life import (
    FoodKeeperRecord,
    describe,
    match_record,
)
from app.modules.inventory.domain import rules as inventory_rules
from app.modules.inventory.domain.entities import Entry
from app.modules.inventory.domain.repositories import EntryRepository

log = logging.getLogger(__name__)

BUSY = "The assistant has reached the AI model's usage limit. Try again later."
OVERLOADED = "The AI model is overloaded right now. Try again in a minute."
FAILED = "The assistant could not answer this time. Try again."
KITCHEN_MAX = 40  # foods listed to the model, most urgent first
RECENT = 10  # messages sent verbatim; older ones reach the model as a summary (ChatStore.summary)
_MENU_BUY = re.compile(r"^[^:]+: (.+) \(to buy: (.+)\)$")  # a menu_lines line: "today, dinner: Soup (to buy: Beef, Dill)"
NUTRIENT_LABELS = {
    "energy_kcal": "energy", "protein": "protein", "fat": "fat", "saturated_fat": "saturated fat", "carbohydrate": "carbohydrate",
    "fiber": "fiber", "sugars": "sugars", "cholesterol": "cholesterol", "sodium": "sodium", "potassium": "potassium",
    "calcium": "calcium", "iron": "iron", "vitamin_c": "vitamin C", "vitamin_a": "vitamin A", "vitamin_d": "vitamin D",
    "vitamin_b12": "vitamin B12",
}  # fmt: skip

# JSON-schema tool declarations, model-agnostic; infrastructure turns them into the provider's format
TOOLS: list[dict[str, Any]] = [
    {"name": "get_kitchen", "description": "What food the user has now: name, place (Fridge, Freezer, Pantry), condition, days to its best-before date, and the USDA FoodKeeper storage times of each food. Use for any question about their own food.",
     "parameters": {"type": "object", "properties": {}}},
    {"name": "lookup_storage", "description": "USDA FoodKeeper storage times and tips for one food (pantry, fridge, freezer). Required before stating any storage time.",
     "parameters": {"type": "object", "properties": {"food": {"type": "string", "description": "Food name in English, e.g. 'cooked rice', 'raw chicken'"}}, "required": ["food"]}},
    {"name": "lookup_nutrition", "description": "USDA FoodData Central nutrients per 100 g for one food. Required before stating any nutrient amount.",
     "parameters": {"type": "object", "properties": {"food": {"type": "string", "description": "Specific English name with its state, e.g. 'chicken breast raw', 'rice white cooked', 'egg whole raw'"}}, "required": ["food"]}},
    {"name": "suggest_recipes", "description": "Recipes from the app's recipe book (about 1,300 dishes, the user's allergens left out): those using food to use soon and what the user has first, with what is missing; or the dishes named like `query`.",
     "parameters": {"type": "object", "properties": {
         "query": {"type": "string", "description": "A dish name to look up, in Vietnamese or English, if the user named one"},
         "max_minutes": {"type": "integer", "description": "Longest preparation time, if the user gave one"}}}},
    {"name": "get_shopping_list", "description": "The user's open shopping list.", "parameters": {"type": "object", "properties": {}}},
    {"name": "propose_shopping_items", "description": "Offer to add foods to the shopping list. The app shows a button; nothing is added until the user taps it.",
     "parameters": {"type": "object", "properties": {"items": {"type": "array", "items": {"type": "string"}, "description": "Food names in the user's language"}}, "required": ["items"]}},
    {"name": "propose_profile_update", "description": "Offer to remember a lasting fact the user told you about themselves. The app asks them before saving.",
     "parameters": {"type": "object", "properties": {
         "allergies": {"type": "array", "items": {"type": "string"}, "description": "Food allergies or intolerances"},
         "diet": {"type": "array", "items": {"type": "string"}, "description": "Diet rules, e.g. vegetarian, no pork"},
         "goals": {"type": "array", "items": {"type": "string"}, "description": "Eating goals, e.g. more protein"}}}},
]  # fmt: skip

ToolCall = Callable[[str, dict[str, Any]], Awaitable[str]]


class AssistantModel(Protocol):
    """Streams the reply text, calling `call` for each tool the model asks for. Yields ("delta", text) and
    ("tool", name) events. `summarize` folds older turns into the running summary of a conversation."""

    def run(
        self,
        system: str,
        history: list[tuple[str, str]],
        tools: list[dict[str, Any]],
        call: ToolCall,
    ) -> AsyncGenerator[tuple[str, str]]: ...

    async def summarize(self, previous: str, turns: list[tuple[str, str]]) -> str: ...


class Retriever(Protocol):
    """FoodKeeper passages by meaning, for a food FoodKeeper does not name ("mướp đắng"). Only close matches."""

    async def search(self, query: str) -> list[Cited]: ...


class ChatStore(Protocol):
    async def messages(self, conversation_id: uuid.UUID, last: int | None = None) -> list[Any]: ...
    async def summary(self, conversation_id: uuid.UUID) -> tuple[str, int]: ...  # (text, messages it covers)
    async def save_summary(self, conversation_id: uuid.UUID, text: str, covers: int) -> None: ...
    async def commit(self) -> None: ...


class NutritionSearch(Protocol):
    async def nutrition(self, query: str, k: int = 4) -> list[Any]: ...  # NutritionFood rows


class ShoppingList(Protocol):
    async def __call__(self) -> list[str]: ...  # open item names


def _clean(values: Any, limit: int, length: int) -> list[str]:
    """A list of short strings from the model's arguments: trimmed, de-duplicated, bounded."""
    out: list[str] = []
    for v in values if isinstance(values, list) else []:
        s = str(v).strip()[:length]
        if s and s.lower() not in {o.lower() for o in out}:
            out.append(s)
    return out[:limit]


@dataclass
class Toolbox:
    """The tools of one reply. Every source a tool returns gets a number; the model cites it as [n]."""

    entries: EntryRepository
    advisory: AdvisoryRepository
    nutrition_search: NutritionSearch
    shopping_list: ShoppingList
    records: tuple[FoodKeeperRecord, ...]
    embedder: Embedder | None
    household_id: uuid.UUID
    today: date
    profile: dict[str, Any]
    sources: list[Cited] = field(default_factory=list)
    actions: list[dict[str, Any]] = field(default_factory=list)
    spoiled: dict[str, str] = field(default_factory=dict)  # name -> state, for the fixed notice (rule 1)
    retriever: Retriever | None = None
    menu: list[str] = field(default_factory=list)  # the week menu's coming meals, one line each
    missing: dict[str, list[str]] = field(default_factory=dict)  # dish -> food to buy, from the recipe tool
    _stock: list[Entry] | None = None

    def cite(self, source: Cited) -> int:
        for i, s in enumerate(self.sources, 1):
            if s.ref == source.ref:
                return i
        self.sources.append(source)
        return len(self.sources)

    async def stock(self) -> list[Entry]:
        if self._stock is None:
            self._stock = sorted(
                await self.entries.list(self.household_id, None, "active", None),
                key=inventory_rules.urgency_key,
            )
        return self._stock

    def _line(self, e: Entry) -> str:
        if e.freshness_state == "Rotten":
            self.spoiled[e.name] = "Rotten"
        return kitchen_line(
            e.name,
            e.zone,
            e.freshness_state,
            inventory_rules.days_left(e, self.today),
            inventory_rules.advice(e),
        )

    async def call(self, name: str, args: dict[str, Any]) -> str:
        tool = getattr(self, f"_{name}", None) if any(t["name"] == name for t in TOOLS) else None
        if tool is None:
            return f"There is no tool named {name}."
        result: str = await tool(args)
        return result

    async def _get_kitchen(self, _: dict[str, Any]) -> str:
        stock = (await self.stock())[:KITCHEN_MAX]
        if not stock and not self.menu:
            return "The user's kitchen is empty."
        menu = [f"week menu, {line}" for line in self.menu]
        lines = [*(self._line(e) for e in stock), *menu] if stock else ["no food in stock", *menu]
        n = self.cite(Cited("kitchen", "kitchen", "Your kitchen", "; ".join(lines)))
        out = [f"Source [{n}] Your kitchen:", *(f"- {line}" for line in lines)]
        # The FoodKeeper record of each food, matched by name, so "how do I store what I have" takes one tool call
        # (it took eight lookups and ~35 s before). Not for use-soon or spoiled food: no storage time for it (rule 1)
        storage = []
        for e in stock:
            record = match_record(e.name, list(self.records)) if e.freshness_state not in ("Semi-Fresh", "Rotten") else None
            if record:
                c = Cited(
                    "foodkeeper",
                    f"foodkeeper:{record.id}",
                    record.name + (f" ({record.subtitle})" if record.subtitle else ""),
                    describe(record),
                )
                storage.append(f"- {e.name}: Source [{self.cite(c)}] USDA FoodKeeper, {c.title}: {c.content}")
        if storage:
            out += ["Storage times (USDA FoodKeeper):", *storage]
        return "\n".join(out)

    async def _lookup_storage(self, args: dict[str, Any]) -> str:
        food = str(args.get("food") or "").strip()[:80]
        if not food:
            return "Give a food name."
        q = food.lower()
        # Rule 1: the user's own use-soon or spoiled food gets its fixed advice, never a storage time
        flagged = [e for e in await self.stock() if e.freshness_state in ("Semi-Fresh", "Rotten") and (e.name.lower() in q or q in e.name.lower())]
        if flagged:
            lines = [self._line(e) for e in flagged]
            n = self.cite(Cited("kitchen", "kitchen", "Your kitchen", "; ".join(lines)))
            return f"Source [{n}] Your kitchen: " + "; ".join(lines) + ". Give only this advice for it, no storage time."
        found: list[Cited] = []
        record = match_record(food, list(self.records))
        if record:
            title = record.name + (f" ({record.subtitle})" if record.subtitle else "")
            found.append(Cited("foodkeeper", f"foodkeeper:{record.id}", title, describe(record)))
        elif self.retriever:
            found += await self.retriever.search(food)
        elif self.embedder:
            for s in await self.advisory.search(await self.embedder.embed_query(food), 2):
                if s.similarity >= MIN_SIMILARITY:
                    found.append(Cited("foodkeeper", s.chunk_id, s.title, s.content))
        if not found:
            return f"USDA FoodKeeper has no record for {food}. Say so; do not give a storage time."
        return "\n".join(f"Source [{self.cite(c)}] USDA FoodKeeper, {c.title}: {c.content}" for c in found)

    async def _lookup_nutrition(self, args: dict[str, Any]) -> str:
        food = str(args.get("food") or "").strip()[:80]
        rows = await self.nutrition_search.nutrition(food) if food else []
        if not rows:
            return f"FoodData Central has no food matching '{food}'. Try a simpler English name, or say there is no data."
        out = []
        for r in rows:
            values = ", ".join(f"{NUTRIENT_LABELS[k]} {v[0]:g} {v[1]}" for k, v in r.nutrients.items() if k in NUTRIENT_LABELS)
            content = f"Per 100 g: {values}."
            n = self.cite(Cited("nutrition", f"fdc:{r.fdc_id}", r.description, content))
            out.append(f"Source [{n}] USDA FoodData Central, {r.description}: {content}")
        return "\n".join(out)

    async def _suggest_recipes(self, args: dict[str, Any]) -> str:
        minutes = args.get("max_minutes")
        query = str(args.get("query") or "").strip()[:80]
        found = await browse_recipes(
            self.advisory, self.entries, self.household_id, self.today, query=query,
            equipment=set(self.profile.get("equipment") or []),
            max_minutes=int(minutes) if isinstance(minutes, int | float) and minutes > 0 else None,
            allergies=list(self.profile.get("allergies") or []),
        )  # fmt: skip
        if not found:
            if query:
                return f"The app's recipe book has no dish named {query!r} that fits the user's tools, time and allergens."
            return "No recipe in the app's recipe book fits the user's tools, time and allergens."
        lines = []
        for s in found[:3]:
            have = [u.ingredient.name + (" (use soon)" if u.use_soon else "") for u in s.uses if u.entry_id]
            missing = [u.ingredient.name for u in s.uses if not u.entry_id]
            if missing:
                self.missing[s.recipe.name] = missing
            steps =" ".join(s.recipe.instructions if query else s.recipe.instructions[:6])  # all steps for a named dish
            lines.append(f"{s.recipe.name}: {s.recipe.prep_time_minutes} min, {s.match_percentage}% of the ingredients at home; "
                         f"have: {', '.join(have) or 'none'}; missing: {', '.join(missing) or 'none'}. Steps: {steps}")  # fmt: skip
        n = self.cite(Cited("recipes", "recipes", "App recipe book", "\n".join(lines)))
        return f"Source [{n}] the app's recipe book:\n" + "\n".join(f"- {line}" for line in lines)

    async def _get_shopping_list(self, _: dict[str, Any]) -> str:
        names = await self.shopping_list()
        if not names:
            return "The shopping list is empty."
        n = self.cite(Cited("shopping", "shopping", "Your shopping list", ", ".join(names)))
        return f"Source [{n}] Your shopping list: " + ", ".join(names)

    async def offer_missing(self, reply: str) -> None:
        """The button the model forgot (2026-12-20: it asked "add the missing food?" and proposed nothing): the food
        still to buy for each dish the reply names, from the recipe tool and the week menu."""
        if any(a["type"] == "shopping" for a in self.actions):
            return
        missing = dict(self.missing)
        for line in self.menu:
            if m := _MENU_BUY.match(line):
                missing.setdefault(m[1], m[2].split(", "))
        said = reply.lower()
        # The dish by its name, or the food it lacks by its own (2026-12-30: "bánh xèo chay" for "Bánh xèo miền Nam")
        items = list(dict.fromkeys(i for dish, need in missing.items() for i in need if dish.lower() in said or i.lower() in said))
        if items:
            await self._propose_shopping_items({"items": items})

    async def _propose_shopping_items(self, args: dict[str, Any]) -> str:
        items = _clean(args.get("items"), 10, 80)
        if not items:
            return "No items given."
        self.actions.append({"type": "shopping", "items": items})
        return "Shown to the user as a button to add " + ", ".join(items) + ". Nothing is added until they tap it."

    async def _propose_profile_update(self, args: dict[str, Any]) -> str:
        changes = {}
        for key, limit in (("allergies", 20), ("diet", 20), ("goals", 10)):
            known = {str(v).lower() for v in self.profile.get(key) or []}
            new = [v for v in _clean(args.get(key), limit, 60) if v.lower() not in known]
            if new:
                changes[key] = new
        if not changes:
            return "Nothing new to remember: the profile already has it."
        self.actions.append({"type": "profile", "changes": changes})
        return "Shown to the user as a button to save this to their profile. Nothing is saved until they tap it."


def profile_text(profile: dict[str, Any]) -> str:
    parts = [
        f"{label}: {', '.join(profile.get(key) or []) or 'none given'}"
        for key, label in (
            ("allergies", "Allergies"),
            ("diet", "Diet"),
            ("goals", "Goals"),
        )
    ]
    return "; ".join(parts) + f"; cooks for {profile.get('household_size') or 2}"


@dataclass(frozen=True)
class Done:
    reply: Reply
    actions: list[dict[str, Any]]
    notices: list[dict[str, str]]


def with_context(system: str, kitchen: str, summary: str) -> str:
    """The system prompt plus what the assistant knows before the user asks: their kitchen now (its sources are
    already numbered, cite them as given) and the summary of the older part of the conversation."""
    parts = [
        system,
        f"The user's kitchen right now (already looked up; cite these sources as numbered):\n{kitchen}",
    ]
    if summary:
        parts.append(f"Summary of the earlier part of this conversation (for context only, it holds no sources):\n{summary}")
    return "\n\n".join(parts)


async def answer(
    model: AssistantModel,
    toolbox: Toolbox,
    system: str,
    history: list[tuple[str, str]],
    question: str,
    summary: str = "",
) -> AsyncIterator[tuple[str, str] | Done]:
    """One reply: streams ("delta", text) / ("tool", name) while the model works, then the checked reply as Done.
    The deltas are the checked finished sentences only (guard.visible_so_far), never the model's raw text.
    A quota or overload error becomes ("error", message) instead of an exception."""
    text = ""
    try:
        system = with_context(system, await toolbox.call("get_kitchen", {}), summary)
        for attempt in range(2):
            # Nothing is shown until the start is judged: a reply that opens with the model's reasoning is cut off
            # and asked again once, its proposals dropped.
            text = shown = ""
            judged = leaked = False
            stream = model.run(system, [*history, ("user", question)], TOOLS, toolbox.call)
            try:
                async for kind, value in stream:
                    if kind != "delta":
                        yield kind, value
                        continue
                    text += value
                    if not judged:
                        start = text.strip()
                        if len(start.split()) < guard.THINKING_WORDS and "\n" not in start:
                            continue
                        leaked = guard.is_thinking(text, question)
                        if leaked:
                            break
                        judged = True
                    now = guard.visible_so_far(text, toolbox.sources)
                    if len(now) > len(shown) and now.startswith(shown):
                        yield "delta", now[len(shown) :]
                        shown = now
            finally:
                await stream.aclose()
            if not (leaked or (not judged and guard.is_thinking(text, question))):
                break
            log.warning("Assistant reply began with the model's reasoning (attempt %d): %.120r", attempt + 1, text)
            toolbox.actions.clear()
            toolbox.missing.clear()
        else:
            yield "error", FAILED
            return
    except Exception as exc:
        if is_rate_limited(exc):
            yield "error", BUSY
        elif is_overloaded(exc):
            yield "error", OVERLOADED
        else:
            log.exception("Assistant reply failed")
            yield "error", FAILED
        return
    reply = guard.check_reply(text, toolbox.sources)
    await toolbox.offer_missing(reply.text)
    if not any(a.get("type") == "shopping" for a in toolbox.actions):
        reply = replace(reply, text=guard.without_shopping_question(reply.text))
    notices =[{"food": name, "state": state} for name, state in toolbox.spoiled.items()]
    yield Done(reply, toolbox.actions, notices)


def history_of(messages: list[Any]) -> list[tuple[str, str]]:
    """Earlier turns for the model, without their old [n] citations."""
    return [(m.role, guard.plain_history(m.content)) for m in messages if m.content]


async def refresh_summary(model: AssistantModel, chats: ChatStore, conversation_id: uuid.UUID) -> None:
    """Fold the turns that fell out of the RECENT window into the conversation's summary (one small model call, only
    when there is something new to fold). A failure keeps the old summary: it is context, not a source."""
    messages = await chats.messages(conversation_id)
    text, covers = await chats.summary(conversation_id)
    upto = max(0, len(messages) - RECENT)
    if upto <= covers:
        return
    try:
        new = await model.summarize(text, history_of(messages[covers:upto]))
    except Exception:  # quota, overload: try again after the next reply
        log.warning("Conversation summary failed", exc_info=True)
        return
    await chats.save_summary(conversation_id, new.strip()[:4000], upto)
    await chats.commit()


def title_of(question: str) -> str:
    q = " ".join(question.split())
    return q if len(q) <= 60 else q[:57].rstrip() + "…"
