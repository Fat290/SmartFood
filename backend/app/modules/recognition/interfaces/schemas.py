import uuid
from datetime import date, datetime

from pydantic import BaseModel, Field

from app.modules.advisory.interfaces.schemas import ZoneAdviceRead
from app.modules.inventory.domain.entities import Unit, Zone
from app.modules.inventory.interfaces.schemas import MAX_NAME, MAX_QUANTITY, EntryRead
from app.modules.recognition.domain.entities import Freshness, ScanStatus, StateSource


class BoxRead(BaseModel):
    x: float = Field(..., description="Left edge, 0-1 of the photo width")
    y: float = Field(..., description="Top edge, 0-1 of the photo height")
    width: float = Field(..., description="0-1 of the photo width")
    height: float = Field(..., description="0-1 of the photo height")


class OpinionRead(BaseModel):
    name: str = Field(..., description="Food name this model gave")
    freshness: Freshness | None = Field(..., description="State this model gave; null when it gave none")


class ScanItemRead(BaseModel):
    detection_id: uuid.UUID = Field(..., description="Detection id")
    assessment_id: uuid.UUID = Field(..., description="Assessment id; send it back on confirm")
    box: BoxRead = Field(..., description="Where the item is in the photo")
    detection_confidence: float = Field(..., description="0-1: confidence of the box")
    name: str = Field(..., description="Predicted food name")
    category: str | None = Field(..., description="Predicted food category, e.g. Fruit, Dry Goods")
    food_confidence: float | None = Field(..., description="0-1: confidence of the name")
    freshness: Freshness | None = Field(..., description="Predicted state; null when not judged (packaged, dry goods)")
    freshness_confidence: float | None = Field(..., description="0-1: confidence of the state")
    state_source: StateSource = Field(..., description="classifier (7 trained foods), vision_llm, or user")
    needs_confirmation: bool = Field(..., description="Rule 1 human-in-the-loop: the user must confirm before storing")
    is_confirmed: bool = Field(..., description="Already confirmed and stored")
    detector: OpinionRead | None = Field(..., description="What the ONNX models said (detector name, classifier state)")
    llm: OpinionRead | None = Field(..., description="What the Gemini cross-check said")
    disagree: bool = Field(..., description="ONNX and Gemini gave a different food or state: ask the user to review it")
    advice: str | None = Field(..., description="Hard-coded advice for the state (never generated)")
    food_item_id: uuid.UUID | None = Field(..., description="Catalogue food matching the name, if any")
    freshness_supported: bool = Field(..., description="The catalogue food is one of the 7 classifier foods")
    default_unit: Unit | None = Field(..., description="Unit of the matching catalogue food; null when there is none")
    suggested_zone: Zone = Field(..., description="Where to keep it: the zone with the latest FoodKeeper date (not the freezer unless it is the only one)")
    storage: list[ZoneAdviceRead] = Field(
        ..., description="USDA FoodKeeper per zone if bought today (date as if fresh; show none for Semi-Fresh or Rotten)"
    )


class ScanRead(BaseModel):
    id: uuid.UUID = Field(..., description="Scan id; poll GET /vision/scans/{id} until status is done or failed")
    image_url: str = Field(..., description="EXIF-free photo")
    status: ScanStatus = Field(..., description="pending, processing, done or failed")
    error_message: str | None = Field(..., description="Why it failed")
    model: str | None = Field(..., description="Model version that produced the result")
    created_at: datetime = Field(..., description="Upload time")
    items: list[ScanItemRead] = Field(..., description="Detections, left to right; empty until done")


class ScanSummaryRead(BaseModel):
    id: uuid.UUID = Field(..., description="Scan id")
    image_url: str = Field(..., description="EXIF-free photo")
    status: ScanStatus = Field(..., description="pending, processing, done or failed")
    item_count: int = Field(..., description="Detections found")
    created_at: datetime = Field(..., description="Upload time")


class ConfirmItem(BaseModel):
    assessment_id: uuid.UUID | None = Field(None, description="From the scan; null for an item added by hand")
    merged_assessment_ids: list[uuid.UUID] = Field(
        default_factory=list, max_length=50, description="Other detections of the same food shown as this one row; confirmed with it"
    )
    name: str = Field(..., min_length=1, max_length=MAX_NAME, description="Name as reviewed by the user")
    food_item_id: uuid.UUID | None = Field(None, description="Catalogue food, if any")
    storage_section_id: uuid.UUID = Field(..., description="Where to keep it")
    quantity: float = Field(1, gt=0, le=MAX_QUANTITY, description="Amount")
    unit: Unit | None = Field(None, description="Defaults to the catalogue unit")
    expiry_date: date | None = Field(None, description="Best-before; defaults from the catalogue")
    freshness: Freshness | None = Field(None, description="State as reviewed; Rotten is refused (discard, do not store)")
    category: str | None = Field(None, max_length=40, description="Category, kept for foods outside the catalogue")


class ConfirmRequest(BaseModel):
    items: list[ConfirmItem] = Field(..., min_length=1, max_length=50, description="Items the user approved")


class ConfirmResponse(BaseModel):
    entries: list[EntryRead] = Field(..., description="Inventory entries created, linked to their assessments")


class FoodSuggestionRead(BaseModel):
    name: str = Field(..., description="Name to offer: a catalogue food, a Vietnamese name or a USDA FoodKeeper title")
    food_item_id: uuid.UUID | None = Field(..., description="Catalogue food of that name, if any")
    category: str | None = Field(..., description="Catalogue category, if any")
    default_unit: Unit | None = Field(..., description="Catalogue unit, if any")
    suggested_zone: Zone = Field(..., description="Where to keep it, from FoodKeeper: the zone with the latest date")
    storage: list[ZoneAdviceRead] = Field(..., description="USDA FoodKeeper per zone for food bought today")


class FreshnessFoodsRead(BaseModel):
    foods: list[str] = Field(..., description="Foods the freshness model names, e.g. banana, bell pepper; empty when this server has none")
    states: list[Freshness] = Field(..., description="States the model tells apart")
    guide: float = Field(..., description="Side of the judged square at first, as a share of the photo's shorter side")
    smallest: float = Field(..., description="Shortest side the user may drag the frame to, same share")


class StateProbabilityRead(BaseModel):
    state: Freshness = Field(..., description="A state the classifier tells apart")
    probability: float = Field(..., description="0-1, calibrated")


class FreshnessCheckRead(BaseModel):
    food: str | None = Field(..., description="Food the model named; null for one it does not know (other), which gets no state")
    food_confidence: float = Field(..., description="0-1: probability of the food the model named")
    freshness: Freshness | None = Field(..., description="The model's state; null for other, or when it is under 0.7 sure: the user judges")
    confidence: float = Field(..., description="0-1: probability of the most likely state")
    probabilities: list[StateProbabilityRead] = Field(..., description="Every state, in the classifier's order")
    advice: str | None = Field(..., description="Hard-coded advice for the state (never generated); null without a state")
    model: str = Field(..., description="Classifier version")
