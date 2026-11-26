import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
    false,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base, UUIDPk, created_at, one_of
from app.modules.inventory.infrastructure.models import FRESHNESS_LABELS

TASK_TYPES = ("detection", "freshness", "vision_llm", "embedding")
SCAN_STATUSES = ("pending", "processing", "done", "failed")
# CLAUDE.md rule 1: the classifier decides for the 7 routed foods, the vision-LLM for the rest; "user" after a correction
STATE_SOURCES = ("classifier", "vision_llm", "user")


class AIModelVersion(UUIDPk, Base):
    __tablename__ = "ai_model_versions"
    __table_args__ = (
        CheckConstraint(one_of("task_type", TASK_TYPES), name="task_type"),
        UniqueConstraint("name", "version_tag", name="uq_ai_model_versions_name_version"),
    )

    name: Mapped[str] = mapped_column(String(80))
    task_type: Mapped[str] = mapped_column(String(20))
    version_tag: Mapped[str] = mapped_column(String(40))
    is_active: Mapped[bool] = mapped_column(server_default=false())
    created_at: Mapped[datetime] = created_at()


class AIScan(UUIDPk, Base):
    __tablename__ = "ai_scans"
    __table_args__ = (CheckConstraint(one_of("scan_status", SCAN_STATUSES), name="scan_status"),)

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    image_url: Mapped[str] = mapped_column(Text)  # EXIF already stripped (backend/CLAUDE.md)
    scan_status: Mapped[str] = mapped_column(String(20), server_default=text("'pending'"))
    model_version_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("ai_model_versions.id", ondelete="SET NULL"))
    error_message: Mapped[str | None] = mapped_column(Text)  # why a scan failed, shown to the user
    created_at: Mapped[datetime] = created_at()


class AIDetection(UUIDPk, Base):
    __tablename__ = "ai_detections"
    __table_args__ = (CheckConstraint("detection_confidence BETWEEN 0 AND 1", name="detection_confidence"),)

    scan_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("ai_scans.id", ondelete="CASCADE"), index=True)
    crop_image_url: Mapped[str | None] = mapped_column(Text)
    # Normalised to the image size (0..1), top-left origin
    bbox_x: Mapped[float]
    bbox_y: Mapped[float]
    bbox_width: Mapped[float]
    bbox_height: Mapped[float]
    detection_confidence: Mapped[float]


class FreshnessAssessment(UUIDPk, Base):
    __tablename__ = "freshness_assessments"
    __table_args__ = (
        CheckConstraint(one_of("freshness_label", FRESHNESS_LABELS), name="freshness_label"),
        CheckConstraint(one_of("state_source", STATE_SOURCES), name="state_source"),
        CheckConstraint(one_of("detector_freshness_label", FRESHNESS_LABELS), name="detector_freshness_label"),
        CheckConstraint(one_of("llm_freshness_label", FRESHNESS_LABELS), name="llm_freshness_label"),
    )

    detection_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("ai_detections.id", ondelete="CASCADE"), index=True)
    predicted_food_name: Mapped[str] = mapped_column(String(120))
    predicted_category: Mapped[str | None] = mapped_column(String(40))
    food_confidence: Mapped[float | None]
    freshness_label: Mapped[str | None] = mapped_column(String(20))  # NULL: not judged from the photo (packaged, dry goods)
    freshness_confidence: Mapped[float | None]  # NULL when not assessed
    model_version_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("ai_model_versions.id", ondelete="SET NULL"))
    state_source: Mapped[str] = mapped_column(String(20))
    # Human-in-the-loop (rule 1): low confidence or an unsupported food must be confirmed before it is stored
    needs_confirmation: Mapped[bool] = mapped_column(server_default=false())
    is_confirmed: Mapped[bool] = mapped_column(server_default=false())
    # Both opinions of the tiered pipeline (ONNX first, then the Gemini cross-check); NULL when that model gave none
    detector_food_name: Mapped[str | None] = mapped_column(String(120))
    detector_freshness_label: Mapped[str | None] = mapped_column(String(20))
    llm_food_name: Mapped[str | None] = mapped_column(String(120))
    llm_freshness_label: Mapped[str | None] = mapped_column(String(20))
    models_disagree: Mapped[bool] = mapped_column(server_default=false())
    created_at: Mapped[datetime] = created_at()


class AssessmentCorrection(UUIDPk, Base):
    """UC11: every manual relabel, kept as a log for evaluation and retraining."""

    __tablename__ = "assessment_corrections"
    __table_args__ = (
        CheckConstraint(one_of("old_freshness_label", FRESHNESS_LABELS), name="old_freshness_label"),
        CheckConstraint(one_of("new_freshness_label", FRESHNESS_LABELS), name="new_freshness_label"),
    )

    assessment_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("freshness_assessments.id", ondelete="CASCADE"), index=True)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    old_food_name: Mapped[str] = mapped_column(String(120))
    new_food_name: Mapped[str | None] = mapped_column(String(120))
    old_freshness_label: Mapped[str | None] = mapped_column(String(20))  # NULL: not assessed
    new_freshness_label: Mapped[str | None] = mapped_column(String(20))  # NULL: not assessed
    created_at: Mapped[datetime] = created_at()
