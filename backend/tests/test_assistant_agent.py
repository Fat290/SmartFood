"""The assistant on LangChain + LangGraph (2026-12-01), with fake models: no Gemini call."""

import asyncio
import uuid
from datetime import date
from types import SimpleNamespace
from typing import Any

from langchain_core.messages import AIMessage

from app.modules.advisory.application import assistant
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
