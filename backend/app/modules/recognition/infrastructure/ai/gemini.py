from pydantic import BaseModel

from app.core import gemini
from app.modules.recognition.domain.entities import Box, DetectedFood
from app.modules.recognition.infrastructure.ai.prompts import (
    PROMPT,
    GeminiItem,
    GeminiScan,
)


def _box(item: GeminiItem) -> Box | None:
    """Gemini's [ymin, xmin, ymax, xmax] on 0-1000 -> x, y, width, height on 0-1. None for a malformed box."""
    if len(item.box_2d) != 4:
        return None
    ymin, xmin, ymax, xmax = (min(1000, max(0, v)) / 1000 for v in item.box_2d)
    if xmax <= xmin or ymax <= ymin:
        return None
    return Box(x=xmin, y=ymin, width=xmax - xmin, height=ymax - ymin)


def _probability(value: float) -> float:
    return min(1.0, max(0.0, value))


def to_detections(scan: GeminiScan) -> list[DetectedFood]:
    found = []
    for item in scan.items:
        box = _box(item)
        if box is None or not item.name.strip():
            continue
        found.append(
            DetectedFood(
                name=item.name.strip(),
                category=item.category,
                box=box,
                detection_confidence=_probability(item.confidence),
                food_confidence=_probability(item.confidence),
                freshness=None,  # the shopping scan judges no freshness (2026-12-15)
                freshness_confidence=None,
                state_source="vision_llm",
            )
        )
    return found


class GeminiVisionInference:
    """The shopping scan in one Gemini call: boxes, names and categories as strict JSON."""

    task_type = "vision_llm"

    def __init__(self, model: str) -> None:
        self.model = model
        self._client = gemini.client()  # key, timeout and no-retry from app.core.gemini

    async def analyse(self, image: bytes) -> list[DetectedFood]:
        return to_detections(await self._ask(PROMPT, image, GeminiScan))

    async def _ask[T: BaseModel](self, prompt: str, image: bytes, schema: type[T]) -> T:
        return await gemini.ask_json(self._client, self.model, prompt, image, schema)  # run_scan maps errors
