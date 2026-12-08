"""Ports of the recognition context. The pipeline runs in tiers (root CLAUDE.md §1b, rule 1):

1. ObjectDetector (YOLO11s, ONNX) finds food boxes and names the food type, which picks the Tier 2 branch,
2. FreshnessClassifier (ONNX, one per branch) decides the state of the routed foods,
3. Gemini cross-checks the names and states, gives the state of every other food and adds the foods ONNX missed.

infrastructure/ai/tiered.py does all three behind VisionInference; with no ONNX models on the machine a single
Gemini call (infrastructure/ai/gemini.py) does them instead, so the use cases never see the difference.
"""

from typing import Protocol

from app.modules.recognition.domain.entities import Box, DetectedFood, Freshness


class VisionInference(Protocol):
    """Photo in, detected foods out. `model` names the model version, stored with each scan."""

    model: str
    task_type: str

    async def analyse(self, image: bytes, mime_type: str) -> list[DetectedFood]: ...


class ObjectDetector(Protocol):
    """Tier 1: (box, detector class name, confidence) of each food in a photo. CPU-bound: call it in a thread."""

    def detect(self, image: bytes) -> list[tuple[Box, str, float]]: ...


class FreshnessClassifier(Protocol):
    """Tier 2: state and confidence of one crop, and whether the confidence is under the branch's HITL threshold.
    CPU-bound: call it in a thread."""

    def classify(self, crop: bytes) -> tuple[Freshness, float, bool]: ...


class ImageStorage(Protocol):
    """Keeps a photo and returns the URL the browser loads it from. Only URLs go into PostgreSQL."""

    async def save(self, data: bytes, filename: str, content_type: str, folder: str = "scans") -> str: ...

    async def delete(self, url: str) -> None:
        """Removes a photo it saved; a URL it does not know is left alone."""
        ...
