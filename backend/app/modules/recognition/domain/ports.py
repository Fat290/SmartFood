"""Ports of the recognition context (root CLAUDE.md §1b, user decision 2026-12-15), two separate tasks:

1. VisionInference: the shopping scan. Gemini names and counts the foods in a photo; it judges no freshness.
2. FreshnessClassifier: the freshness tab. One ONNX model names one piece of produce and judges its freshness.
"""

from typing import Protocol

from app.modules.recognition.domain.entities import DetectedFood, Freshness


class VisionInference(Protocol):
    """Photo in, detected foods out. `model` names the model version, stored with each scan."""

    model: str
    task_type: str

    async def analyse(self, image: bytes) -> list[DetectedFood]: ...


class FreshnessClassifier(Protocol):
    """For one crop: the food it names (None for one it does not know), the probability of that food, and the
    probability of each state. CPU-bound: call it in a thread."""

    version: str
    foods: list[str]  # the foods it can name
    states: list[Freshness]

    def classify(self, crop: bytes) -> tuple[str | None, float, dict[Freshness, float]]: ...


class ImageStorage(Protocol):
    """Keeps a photo and returns the URL the browser loads it from. Only URLs go into PostgreSQL."""

    async def save(self, data: bytes, filename: str, content_type: str, folder: str = "scans") -> str: ...

    async def delete(self, url: str) -> None:
        """Removes a photo it saved; a URL it does not know is left alone."""
        ...
