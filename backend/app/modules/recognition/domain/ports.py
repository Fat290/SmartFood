"""Ports of the recognition context. The pipeline is meant to run in three tiers (CLAUDE.md rule 1):

1. ObjectDetector (YOLO11, ONNX) finds food boxes,
2. FreshnessClassifier (ONNX) decides the state for the 7 foods it is trained on,
3. the vision-LLM names each crop and decides the state for everything else.

Until the ONNX models are exported (ML-2.2, ML-2.3) one VisionInference implementation does all three with Gemini;
a tiered implementation can replace it behind the same port without touching the use cases.
"""

from typing import Protocol

from app.modules.recognition.domain.entities import Box, DetectedFood, Freshness


class VisionInference(Protocol):
    """Photo in, detected foods out. `model` names the model version, stored with each scan."""

    model: str
    task_type: str

    async def analyse(self, image: bytes, mime_type: str) -> list[DetectedFood]: ...


class ObjectDetector(Protocol):
    """Tier 1 (not implemented yet): boxes of food in a photo, no names."""

    async def detect(self, image: bytes) -> list[tuple[Box, float]]: ...


class FreshnessClassifier(Protocol):
    """Tier 2 (not implemented yet): state and confidence of one crop of a supported food."""

    async def classify(self, crop: bytes) -> tuple[Freshness, float]: ...


class ImageStorage(Protocol):
    """Keeps a photo and returns the URL the browser loads it from. Only URLs go into PostgreSQL."""

    async def save(self, data: bytes, filename: str, content_type: str, folder: str = "scans") -> str: ...
