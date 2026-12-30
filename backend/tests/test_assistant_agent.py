"""The assistant on LangChain + LangGraph (2026-12-01), with fake models: no Gemini call."""

import asyncio
import uuid
from datetime import date
from types import SimpleNamespace
from typing import Any

from langchain_core.messages import AIMessage

from app.modules.advisory.application import assistant
from app.modules.advisory.domain.recipes import Ingredient, Recipe
from app.modules.advisory.infrastructure import assistant_ai


class NoStock:
    async def list(self, *args: Any) -> list[Any]:
        return []


def toolbox() -> assistant.Toolbox:
    async def shopping() -> list[str]:
        return []

    return assistant.Toolbox(
        entries=NoStock(),  # type: ignore[arg-type]
        advisory=None,  # type: ignore[arg-type]
        nutrition_search=None,  # type: ignore[arg-type]
        shopping_list=shopping,
        records=(),
        embedder=None,
        household_id=uuid.uuid4(),
        today=date(2026, 12, 1),
        profile={},
    )


class Recorder:
    """A model that answers "ok" and keeps the prompt it got."""

    def __init__(self) -> None:
        self.system = ""

    async def run(self, system: str, history: list[tuple[str, str]], tools: list[dict[str, Any]], call: Any) -> Any:
        self.system = system
        yield "delta", "ok"

    async def summarize(self, previous: str, turns: list[tuple[str, str]]) -> str:
        return f"{previous}|{len(turns)}"


def test_week_menu_is_part_of_the_kitchen_source() -> None:
    box = toolbox()
    box.menu = ["today, dinner: Soup (to buy: Beef)"]
    text = asyncio.run(box.call("get_kitchen", {}))
    assert "Source [1] Your kitchen" in text and "- week menu, today, dinner: Soup (to buy: Beef)" in text and "no food in stock" in text


def test_recipe_tool_reads_the_library_by_name_without_allergens() -> None:
    def dish(name: str, food: str, steps: int = 8) -> Recipe:
        return Recipe(uuid.uuid4(), name, None, 20, "easy", [], [], 2, [Ingredient(None, food, None, None)],
                      [f"step {i}" for i in range(1, steps + 1)], source="bachhoaxanh")  # fmt: skip

    class Library:
        async def recipes(self) -> list[Recipe]:
            return [dish("Canh chua cá lóc", "cá lóc"), dish("Gỏi gà đậu phộng", "đậu phộng"), dish("Rau muống xào tỏi", "rau muống")]

    box = toolbox()
    box.advisory, box.profile = Library(), {"allergies": ["đậu phộng"]}  # type: ignore[assignment]
    # Nothing at home: the library still answers, and the allergen dish is never offered (2026-12-20)
    text = asyncio.run(box.call("suggest_recipes", {}))
    assert "Canh chua cá lóc" in text and "Rau muống xào tỏi" in text and "đậu phộng" not in text and "step 7" not in text
    # A named dish is found without diacritics, with all its steps
    text = asyncio.run(box.call("suggest_recipes", {"query": "canh chua ca loc"}))
    assert "Canh chua cá lóc" in text and "step 8" in text and "Rau muống" not in text
    assert box.missing["Canh chua cá lóc"] == ["cá lóc"]  # kept for the shopping button the model may forget
    asyncio.run(box.offer_missing("Nấu canh chua cá lóc nhé."))
    assert box.actions == [{"type": "shopping", "items": ["cá lóc"]}]
    # The reply names the dish its own way but lists what to buy (2026-12-30, real Gemini: "bánh xèo chay")
    box.actions.clear()
    asyncio.run(box.offer_missing("Làm món canh chua chay nhé. Cần mua: cá lóc."))
    assert box.actions == [{"type": "shopping", "items": ["cá lóc"]}]
    assert "no dish named 'gỏi gà'" in asyncio.run(box.call("suggest_recipes", {"query": "gỏi gà"}))


def test_kitchen_and_summary_reach_the_prompt_before_the_question() -> None:
    model = Recorder()

    async def go() -> list[Any]:
        return [e async for e in assistant.answer(model, toolbox(), "SYSTEM", [], "hi", summary="they cook pho")]

    events = asyncio.run(go())
    assert isinstance(events[-1], assistant.Done) and events[-1].reply.text == "ok"
    assert model.system.startswith("SYSTEM") and "The user's kitchen is empty." in model.system and "they cook pho" in model.system


class Talker(Recorder):
    """A model whose reply arrives in small pieces, one sentence with an uncited figure among them."""

    async def run(self, system: str, history: list[tuple[str, str]], tools: list[dict[str, Any]], call: Any) -> Any:
        for piece in ("Táo ngon. Một quả", " có 95 kc", "al. Ăn táo ", "tốt cho tim. Hết"):
            yield "delta", piece


def test_the_stream_never_sends_an_unchecked_figure() -> None:
    async def go() -> list[Any]:
        return [e async for e in assistant.answer(Talker(), toolbox(), "SYSTEM", [], "hi")]

    events = asyncio.run(go())
    streamed = "".join(v for e in events if isinstance(e, tuple) and e[0] == "delta" for v in [e[1]])
    assert streamed == "Táo ngon. Ăn táo tốt cho tim." and "95" not in streamed
    assert isinstance(events[-1], assistant.Done) and events[-1].reply.text.startswith("Táo ngon. Ăn táo tốt cho tim. Hết")


class Asker(Recorder):
    """Ends with a shopping question; proposes the items only when told to (2026-12-20: it asked with no button)."""

    def __init__(self, propose: bool) -> None:
        super().__init__()
        self.propose = propose

    async def run(self, system: str, history: list[tuple[str, str]], tools: list[dict[str, Any]], call: Any) -> Any:
        if self.propose:
            await call("propose_shopping_items", {"items": ["Parmesan"]})
        yield "delta", "Nấu Moussaka nhé.\n- Còn thiếu: Parmesan.\n\nThêm các nguyên liệu còn thiếu vào danh sách mua sắm không?"


def test_a_shopping_question_needs_its_button() -> None:
    def reply(propose: bool, menu: list[str] | None = None) -> assistant.Done:
        box = toolbox()
        box.menu = menu or []

        async def go() -> list[Any]:
            return [e async for e in assistant.answer(Asker(propose), box, "SYSTEM", [], "hi")]

        done = asyncio.run(go())[-1]
        assert isinstance(done, assistant.Done)
        return done

    # No button and nothing known to buy: the question goes
    assert reply(False).reply.text == "Nấu Moussaka nhé.\n- Còn thiếu: Parmesan."
    assert reply(True).reply.text.endswith("danh sách mua sắm không?")
    # The model forgot the button for a dish of the week menu: the app adds it from the menu's own list, and the question stays
    done = reply(False, ["today, dinner: Moussaka (to buy: Parmesan, sốt cà chua)", "Monday 2026-12-21, lunch: Phở"])
    assert done.actions == [{"type": "shopping", "items": ["Parmesan", "sốt cà chua"]}] and done.reply.text.endswith("không?")


class Chats:
    def __init__(self, n: int, summary: str = "", covers: int = 0) -> None:
        self.rows = [SimpleNamespace(role="user" if i % 2 == 0 else "assistant", content=f"m{i}") for i in range(n)]
        self.saved: tuple[str, int] | None = None
        self.state = (summary, covers)

    async def messages(self, conversation_id: uuid.UUID, last: int | None = None) -> list[Any]:
        return self.rows[-last:] if last else self.rows

    async def summary(self, conversation_id: uuid.UUID) -> tuple[str, int]:
        return self.state

    async def save_summary(self, conversation_id: uuid.UUID, text: str, covers: int) -> None:
        self.saved = (text, covers)

    async def commit(self) -> None:
        pass


def test_summary_folds_only_what_left_the_recent_window() -> None:
    within = Chats(assistant.RECENT)  # nothing has left the window yet
    asyncio.run(assistant.refresh_summary(Recorder(), within, uuid.uuid4()))
    assert within.saved is None
    grown = Chats(assistant.RECENT + 4, summary="old", covers=2)  # 4 left the window, 2 were folded before
    asyncio.run(assistant.refresh_summary(Recorder(), grown, uuid.uuid4()))
    assert grown.saved == ("old|2", 4)


class ToolHappyLLM:
    """Always asks for a tool while tools are bound; answers once they are not (the last round)."""

    def __init__(self) -> None:
        self.calls = 0

    def bind_tools(self, tools: list[Any]) -> "ToolHappyLLM":
        bound = ToolHappyLLM()
        bound.calls = -1  # marks the bound copy
        bound.parent = self  # type: ignore[attr-defined]
        return bound

    async def ainvoke(self, messages: list[Any]) -> AIMessage:
        if self.calls == -1:
            self.parent.calls += 1  # type: ignore[attr-defined]
            return AIMessage("", tool_calls=[{"name": "get_shopping_list", "args": {}, "id": f"c{self.parent.calls}"}])  # type: ignore[attr-defined]
        return AIMessage("final answer")


def test_agent_runs_tools_and_answers_after_the_last_round() -> None:
    agent = assistant_ai.LangChainAssistant("gemini-test", "test-key")
    agent._llm = ToolHappyLLM()  # type: ignore[assignment]
    seen: list[str] = []

    async def call(name: str, args: dict[str, Any]) -> str:
        seen.append(name)
        return "The shopping list is empty."

    async def go() -> list[tuple[str, str]]:
        return [e async for e in agent.run("SYSTEM", [], assistant.TOOLS, call)]

    events = asyncio.run(go())
    assert [e for e in events if e[0] == "tool"] == [("tool", "get_shopping_list")] * assistant_ai.MAX_ROUNDS
    assert seen == ["get_shopping_list"] * assistant_ai.MAX_ROUNDS


class Leaker(Recorder):
    """Writes its reasoning as the reply the first `leaks` times (2026-12-20), proposing an item each time."""

    def __init__(self, leaks: int) -> None:
        super().__init__()
        self.leaks = leaks
        self.calls = 0
        self.closed = 0

    async def run(self, system: str, history: list[tuple[str, str]], tools: list[dict[str, Any]], call: Any) -> Any:
        self.calls += 1
        try:
            if self.calls <= self.leaks:
                await call("propose_shopping_items", {"items": ["Parmesan"]})
                for piece in ("User asks what can be cooked ", "with ingredients in the kitchen.\n", "Let's write a reply. ", "Hôm nay nấu canh."):
                    yield "delta", piece
            else:
                yield "delta", "Hôm nay nấu canh chua cá lóc nhé, có sẵn cá ở nhà.\n"
        finally:
            self.closed += 1


def test_a_reply_that_starts_with_reasoning_is_asked_again_once() -> None:
    def events(leaks: int) -> tuple[Leaker, list[Any]]:
        model = Leaker(leaks)

        async def go() -> list[Any]:
            return [e async for e in assistant.answer(model, toolbox(), "SYSTEM", [], "Hôm nay nấu gì?")]

        return model, asyncio.run(go())

    model, got = events(1)
    streamed = "".join(e[1] for e in got if isinstance(e, tuple) and e[0] == "delta")
    assert model.calls == 2 and model.closed == 2 and "User asks" not in streamed and streamed.startswith("Hôm nay nấu canh chua")
    assert isinstance(got[-1], assistant.Done) and got[-1].actions == []  # the leaked turn's proposal is dropped
    model, got = events(2)
    assert model.calls == 2 and got[-1] == ("error", assistant.FAILED) and not any(e[0] == "delta" for e in got if isinstance(e, tuple))
