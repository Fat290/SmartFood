import uuid
from dataclasses import dataclass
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
class DetectedFood:
    """One item an inference service found. freshness None: not judged from the photo (packaged, dry goods)."""

    name: str
    category: str
    box: Box
    detection_confidence: float
    food_confidence: float | None
    freshness: Freshness | None
    freshness_confidence: float | None
    state_source: StateSource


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
    """What the user approved on the review screen. assessment_id None: an item they added by hand."""

    storage_section_id: uuid.UUID
    name: str
    quantity: float
    assessment_id: uuid.UUID | None = None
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
