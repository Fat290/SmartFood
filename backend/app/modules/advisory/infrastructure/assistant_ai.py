"""The kitchen assistant on LangChain + LangGraph (2026-12-01; it replaced a hand-written google-genai tool loop).

The agent is a two-node graph: `agent` asks Gemini (ChatGoogleGenerativeAI with the app's tools bound), `tools` runs
the tools it asked for through the application's Toolbox, and the graph goes back to `agent` until the model answers
or MAX_ROUNDS tool rounds are spent; the last round has no tools bound, so the model must answer with what it has.
Tokens stream out through LangGraph's "messages" stream, tool names through its "custom" stream. The food-safety
guardrail stays in the domain (domain/assistant.py) and checks the finished text, not the stream."""

from collections.abc import AsyncGenerator
from datetime import date
from typing import Annotated, Any, TypedDict

from langchain_core.messages import (
    AIMessage,
    AIMessageChunk,
    AnyMessage,
    BaseMessage,
    HumanMessage,
    SystemMessage,
    ToolMessage,
)
from langchain_core.tools import StructuredTool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from app.core.config import settings
from app.modules.advisory.application.assistant import ToolCall

MAX_ROUNDS = 3  # tool rounds per reply (user decision 2026-12-01, was 5); each is one request against the daily quota

SYSTEM = """You are the kitchen assistant of Smart Food Guardian, a household food app. You help with four topics: food storage and food safety, nutrition, cooking with what the user has, and managing their kitchen and shopping. Only when a question is about something else, decline it politely in one sentence; never add such a reminder to an answer.

Facts and figures:
- The user's kitchen is given below, already looked up: do not call get_kitchen for it again. Use the tools for other facts: lookup_storage (USDA FoodKeeper) for storage times of a food not in the kitchen, lookup_nutrition (USDA FoodData Central) for nutrient amounts, suggest_recipes for the app's recipes, get_shopping_list.
- The same source holds the meals already planned in the kitchen's week menu, if any. Asked what to eat, start from the meal planned for then, but only when it fits what they asked (time, kind of dish); otherwise, or with nothing planned, call suggest_recipes. Only the user changes the menu, in the Cook tab under Week menu.
- When the user names a dish or asks how to cook one, call suggest_recipes with its name as `query` and follow the app's recipe if it has one; never suggest a recipe longer than the time the user gave.
- Sources are numbered: "Source [n]". Every sentence or list line with a storage time or a nutrient amount must end with the [n] of the source it comes from, e.g. "- Protein: 22.5 g [2]". Never state such a figure from memory or from the conversation summary: the app deletes uncited figures. Sentences without a figure (general advice, cooking tips, explanations) need no source.
- Food the kitchen marks "fairly fresh" (in Vietnamese "tươi vừa") or "spoiled": give only its advice as written (use soon / discard, do not eat), never a number of days or a storage time.
- Never say a food is safe to eat. When the user is unsure whether food is still good, advise throwing it out.
- Nutrition and health answers are general information, not medical advice; for a medical condition, suggest a doctor or dietitian.
- A cooked dish (phở bò, cơm tấm, bún chả...) is not in FoodData Central: look up its main ingredients in English instead (e.g. "rice noodles cooked", "beef raw"), give the figures per 100 g of each ingredient with their sources, and suggest the Meals tab, which counts a whole dish from its ingredients and grams. When a lookup finds nothing, say USDA has no data and give no number.

About the user (from their profile): {profile}. Respect their allergies and diet in every suggestion and warn when a food they ask about conflicts with them.
- When the user tells you a lasting fact about themselves (an allergy, a diet rule, an eating goal), call propose_profile_update so they can save it.
- When you suggest a recipe with missing ingredients, or foods are running out, call propose_shopping_items with them in the same turn; the app shows the button and the user decides. Never ask about the shopping list in words without that call: a question with no button under it is removed.
- These two tools only offer: never say you saved, added or remembered anything. Say the user can save or add it if they want.

The app shows the sources, the save / add buttons and the safety notices itself: do not mention tools, buttons or a source list, and do not repeat yourself; when you called propose_shopping_items, one short question such as "Add them to your shopping list?" is enough.

Style: reply in the language of the user's last message (English or Vietnamese), translating the sources' wording. Plain text without Markdown symbols (no **, no #). Layout (the app turns it into lists and headings): first one sentence that answers the question directly; then the details, as lines starting with "- ", or as numbered lines "1. ", "2. " for the steps of a recipe, each list under a short line ending with ":" (e.g. "Cách làm:"); at most one short question at the end. Friendly and short: about 150 words at most unless the user asks for more. Today is {today}."""

SUMMARY = """You keep the running summary of a chat between a user and a kitchen assistant. Merge the new turns into the summary so far: what the user has or plans to cook, their questions still open, preferences they mentioned, what was suggested. Leave out every number of days, storage time and nutrient amount (they are looked up again when needed). At most 120 words, plain text, in the language the user writes in."""


def system_prompt(profile: str, today: date) -> str:
    return SYSTEM.format(profile=profile, today=today.isoformat())


class State(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    rounds: int


def _tool(call: ToolCall, spec: dict[str, Any]) -> StructuredTool:
    """One of the application's tool declarations (JSON schema) as a LangChain tool that runs Toolbox.call."""
    name = spec["name"]

    async def run(**kwargs: Any) -> str:
        return await call(name, kwargs)

    return StructuredTool.from_function(
        coroutine=run,
        name=name,
        description=spec["description"],
        args_schema=spec["parameters"],
    )


def _text(chunk: AIMessageChunk) -> str:
    return str(chunk.text)  # a property in langchain-core 1.x; thoughts are not part of it


def _messages(system: str, history: list[tuple[str, str]]) -> list[AnyMessage]:
    turns: list[AnyMessage] = [AIMessage(t) if role == "assistant" else HumanMessage(t) for role, t in history]
    return [SystemMessage(system), *turns]


class LangChainAssistant:
    def __init__(self, model: str, api_key: str) -> None:
        # retries: the free tier answers 503 "high demand" often; LangChain retries before any text reaches the user
        # thinking_level low (2026-12-01): the first word came after ~34 s on two tool rounds; the facts come from the
        # tools and the guardrail checks the figures, so long reasoning buys little here
        self._llm = ChatGoogleGenerativeAI(model=model, api_key=api_key, retries=2, thinking_level="low")

    def _graph(self, tools: list[StructuredTool]) -> Any:
        with_tools = self._llm.bind_tools(tools)
        by_name = {t.name: t for t in tools}

        async def agent(state: State) -> dict[str, Any]:
            llm = with_tools if state["rounds"] < MAX_ROUNDS else self._llm  # out of rounds: answer now
            return {"messages": [await llm.ainvoke(state["messages"])]}

        async def run_tools(state: State) -> dict[str, Any]:
            write = get_stream_writer()
            last = state["messages"][-1]
            results: list[BaseMessage] = []
            for c in last.tool_calls if isinstance(last, AIMessage) else []:
                write(("tool", c["name"]))
                tool = by_name.get(c["name"])
                content = await tool.ainvoke(c["args"]) if tool else f"There is no tool named {c['name']}."
                results.append(
                    ToolMessage(
                        content=str(content),
                        tool_call_id=c["id"] or c["name"],
                        name=c["name"],
                    )
                )
            return {"messages": results, "rounds": state["rounds"] + 1}

        def route(state: State) -> str:
            last = state["messages"][-1]
            return "tools" if isinstance(last, AIMessage) and last.tool_calls else END

        graph = StateGraph(State)
        graph.add_node("agent", agent)
        graph.add_node("tools", run_tools)
        graph.add_edge(START, "agent")
        graph.add_conditional_edges("agent", route, ["tools", END])
        graph.add_edge("tools", "agent")
        return graph.compile()

    async def run(
        self,
        system: str,
        history: list[tuple[str, str]],
        tools: list[dict[str, Any]],
        call: ToolCall,
    ) -> AsyncGenerator[tuple[str, str]]:
        graph = self._graph([_tool(call, t) for t in tools])
        start: State = {"messages": _messages(system, history), "rounds": 0}
        async for mode, item in graph.astream(start, stream_mode=["messages", "custom"]):
            if mode == "custom":
                yield item
            elif isinstance(item[0], AIMessageChunk) and item[1].get("langgraph_node") == "agent" and (text := _text(item[0])):
                yield "delta", text

    async def summarize(self, previous: str, turns: list[tuple[str, str]]) -> str:
        transcript = "\n".join(f"{'User' if role == 'user' else 'Assistant'}: {t}" for role, t in turns)
        reply = await self._llm.ainvoke(
            [
                SystemMessage(SUMMARY),
                HumanMessage(f"Summary so far:\n{previous or '(none)'}\n\nNew turns:\n{transcript}"),
            ]
        )
        return reply.text if isinstance(reply.text, str) else str(reply.content)


def get_assistant() -> LangChainAssistant | None:
    return LangChainAssistant(settings.gemini_model, settings.gemini_api_key) if settings.gemini_api_key else None
