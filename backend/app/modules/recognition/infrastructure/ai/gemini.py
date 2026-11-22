import base64

from app.core import gemini
from app.modules.recognition.domain.entities import Box, DetectedFood
from app.modules.recognition.infrastructure.ai.prompts import (
    NOT_ASSESSABLE,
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
        interaction = await self._client.aio.interactions.create(
            model=self.model,
            input=[
                {"type": "text", "text": PROMPT},
                {"type": "image", "data": base64.b64encode(image).decode("ascii"), "mime_type": mime_type},
            ],
            response_format={"type": "text", "mime_type": "application/json", "schema": GeminiScan.model_json_schema()},
        )
        text = getattr(interaction, "output_text", None)  # a stream has none; we never ask for one
        if not isinstance(text, str) or not text:
            raise ValueError("Gemini returned no JSON")  # run_scan turns this into a failed scan
        return to_detections(GeminiScan.model_validate_json(text))
