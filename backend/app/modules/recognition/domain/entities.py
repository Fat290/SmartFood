import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal

Freshness = Literal["Fresh", "Semi-Fresh", "Rotten"]
ScanStatus = Literal["pending", "processing", "done", "failed"]
StateSource = Literal["classifier", "vision_llm", "user"]


@dataclass(frozen=True)
class Box:
    """Normalised to the image (0..1), top-left origin."""

    x: float
    y: float
    width: float
    height: float


@dataclass(frozen=True)
class Opinion:
    """What one model said about an item, kept so the review screen can show both when ONNX and Gemini disagree."""

    name: str
    freshness: Freshness | None


@dataclass(frozen=True)
class DetectedFood:
    """One item an inference service found. freshness None: not judged from the photo (packaged, dry goods).
    detector / llm: the ONNX and Gemini opinions behind the name and state (tiered inference only).
    needs_review: the inference service already wants the user to confirm (models disagree, meat / fish, ...).
    disagree: ONNX and Gemini gave a different food or state (Gemini judges "fish" for a tilapia as the same food)."""

    name: str
    category: str | None
    box: Box
    detection_confidence: float
    food_confidence: float | None
    freshness: Freshness | None
    freshness_confidence: float | None
    state_source: StateSource
    detector: Opinion | None = None
    llm: Opinion | None = None
    needs_review: bool = False
    disagree: bool = False


@dataclass(frozen=True)
class ScanItem:
    detection_id: uuid.UUID
    assessment_id: uuid.UUID
    box: Box
    detection_confidence: float
    name: str
    category: str | None
    food_confidence: float | None
    freshness: Freshness | None
    freshness_confidence: float | None
    state_source: StateSource
    needs_confirmation: bool
    is_confirmed: bool
    detector: Opinion | None
    llm: Opinion | None
    disagree: bool


@dataclass(frozen=True)
class Scan:
    id: uuid.UUID
    image_url: str
    status: ScanStatus
    error_message: str | None
    model: str | None
    created_at: datetime
    items: list[ScanItem]


@dataclass(frozen=True)
class ReviewedItem:
    """What the user approved on the review screen. assessment_id None: an item they added by hand.
    merged_assessment_ids: other detections of the same food the review screen showed as this one row (e.g. 10
    apples); they are confirmed with it and the entry gets their quantity."""

    storage_section_id: uuid.UUID
    name: str
    quantity: float
    assessment_id: uuid.UUID | None = None
    merged_assessment_ids: list[uuid.UUID] = field(default_factory=list)
    food_item_id: uuid.UUID | None = None
    unit: str | None = None
    expiry_date: str | None = None  # YYYY-MM-DD
    freshness: Freshness | None = None
    category: str | None = None


@dataclass(frozen=True)
class ScanSummary:
    id: uuid.UUID
    image_url: str
    status: ScanStatus
    item_count: int
    created_at: datetime
