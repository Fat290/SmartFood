"""Gemini adapter for the kitchen assistant: streamed generate_content with function calling, run as a manual loop
(stream a round, execute the tool calls it asked for, send the results back, repeat). The model's own parts are sent
back unchanged, so Gemini 3 thought signatures survive between rounds."""

import asyncio
from collections.abc import AsyncIterator
from datetime import date
from typing import Any

from google.genai import types

from app.core import gemini
from app.core.config import settings
from app.modules.advisory.application.assistant import ToolCall

MAX_ROUNDS = 5  # tool round-trips per reply; each is one model request against the daily quota
RETRY_SECONDS = (2, 5)  # waits before retrying a round that got 503 before any text

SYSTEM = """You are the kitchen assistant of Smart Food Guardian, a household food app. You help with four topics: food storage and food safety, nutrition, cooking with what the user has, and managing their kitchen and shopping. Only when a question is about something else, decline it politely in one sentence; never add such a reminder to an answer.

Facts and figures:
- Use the tools for facts: get_kitchen for what the user has, lookup_storage (USDA FoodKeeper) for storage times, lookup_nutrition (USDA FoodData Central) for nutrient amounts, suggest_recipes for the app's recipes, get_shopping_list.
- Tool results number their sources: "Source [n]". Every sentence or list line with a storage time or a nutrient amount must end with the [n] of the source it comes from, e.g. "- Protein: 22.5 g [2]". Never state such a figure from memory: the app deletes uncited figures. Sentences without a figure (general advice, cooking tips, explanations) need no source.
- Food the kitchen marks "use soon" or "spoiled": give only its advice as written (use soon / discard, do not eat), never a number of days or a storage time.
- Never say a food is safe to eat. When the user is unsure whether food is still good, advise throwing it out.
- Nutrition and health answers are general information, not medical advice; for a medical condition, suggest a doctor or dietitian.

About the user (from their profile): {profile}. Respect their allergies and diet in every suggestion and warn when a food they ask about conflicts with them.
- When the user tells you a lasting fact about themselves (an allergy, a diet rule, an eating goal), call propose_profile_update so they can save it.
- When you suggest a recipe with missing ingredients, or foods are running out, call propose_shopping_items with them right away (do not ask first); the app shows a button and the user decides.
- These two tools only offer: never say you saved, added or remembered anything. Say the user can save or add it if they want.

The app shows the sources, the save / add buttons and the safety notices itself: do not mention tools, buttons or a source list, and do not repeat yourself; one short question such as "Add them to your shopping list?" is enough.

Style: reply in the language of the user's last message (English or Vietnamese), translating the sources' wording. Plain text without Markdown symbols (no **, no #); lists as lines starting with "- ". Friendly and short: about 150 words at most unless the user asks for more. Today is {today}."""


def system_prompt(profile: str, today: date) -> str:
    return SYSTEM.format(profile=profile, today=today.isoformat())


class GeminiAssistant:
    def __init__(self, model: str) -> None:
        self._client = gemini.client()
        self._model = model

    async def run(self, system: str, history: list[tuple[str, str]], tools: list[dict[str, Any]], call: ToolCall) -> AsyncIterator[tuple[str, str]]:
        declarations = [types.FunctionDeclaration(name=t["name"], description=t["description"], parameters_json_schema=t["parameters"]) for t in tools]
        config = types.GenerateContentConfig(
            system_instruction=system,
            tools=[types.Tool(function_declarations=declarations)],
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),  # the loop below runs them
        )
        contents = [types.Content(role="model" if role == "assistant" else "user", parts=[types.Part(text=text)]) for role, text in history]
        for _ in range(MAX_ROUNDS):
            parts: list[types.Part] = []
            for attempt in range(len(RETRY_SECONDS) + 1):
                try:
                    stream = await self._client.aio.models.generate_content_stream(model=self._model, contents=contents, config=config)  # type: ignore[arg-type]
                    async for chunk in stream:
                        for candidate in chunk.candidates or []:
                            for part in (candidate.content.parts if candidate.content else None) or []:
                                parts.append(part)
                                if part.text and not part.thought:
                                    yield "delta", part.text
                    break
                except Exception as exc:
                    # The free tier answers 503 "high demand" often (2026-11-21); retry while nothing of this round
                    # has reached the user, otherwise the caller turns it into an error event
                    if parts or attempt == len(RETRY_SECONDS) or not gemini.is_overloaded(exc):
                        raise
                    await asyncio.sleep(RETRY_SECONDS[attempt])
            calls = [p.function_call for p in parts if p.function_call]
            contents.append(types.Content(role="model", parts=parts))
            if not calls:
                return
            responses = []
            for c in calls:
                name = c.name or ""
                yield "tool", name
                responses.append(types.Part.from_function_response(name=name, response={"result": await call(name, dict(c.args or {}))}))
            contents.append(types.Content(role="user", parts=responses))


def get_assistant() -> GeminiAssistant | None:
    return GeminiAssistant(settings.gemini_model) if settings.gemini_api_key else None
