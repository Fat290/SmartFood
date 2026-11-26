import json

from pydantic import BaseModel

from app.core import gemini
from app.modules.recognition.domain.entities import Box, DetectedFood
from app.modules.recognition.infrastructure.ai.prompts import (
    CHECK_PROMPT,
    NOT_ASSESSABLE,
    PROMPT,
    CrossCheck,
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
        assessed = item.freshness != NOT_ASSESSABLE
        found.append(
            DetectedFood(
                name=item.name.strip(),
                category=item.category,
                box=box,
                detection_confidence=_probability(item.confidence),
                food_confidence=_probability(item.confidence),
                freshness=item.freshness if item.freshness != NOT_ASSESSABLE else None,  # type: ignore[arg-type]
                freshness_confidence=_probability(item.freshness_confidence) if assessed else None,
                state_source="vision_llm",
            )
        )
    return found


class GeminiVisionInference:
    """All three tiers in one Gemini call (until the ONNX models exist): boxes, names and states as strict JSON."""

    task_type = "vision_llm"

    def __init__(self, model: str) -> None:
        self.model = model
        self._client = gemini.client()  # key, timeout and no-retry from app.core.gemini

    async def analyse(self, image: bytes, mime_type: str) -> list[DetectedFood]:
        return to_detections(await self._ask(PROMPT, image, mime_type, GeminiScan))

    async def cross_check(self, image: bytes, mime_type: str, boxes: list[tuple[str, Box]]) -> CrossCheck:
        """Second opinion on the ONNX boxes (id = index in `boxes`), plus the foods they missed."""
        listed = [
            {"id": i, "label": label, "box_2d": [round(v * 1000) for v in (b.y, b.x, b.y + b.height, b.x + b.width)]}
            for i, (label, b) in enumerate(boxes)
        ]
        return await self._ask(CHECK_PROMPT + json.dumps(listed), image, mime_type, CrossCheck)

    async def _ask[T: BaseModel](self, prompt: str, image: bytes, mime_type: str, schema: type[T]) -> T:
        return await gemini.ask_json(self._client, self.model, prompt, image, mime_type, schema)  # run_scan maps errors
