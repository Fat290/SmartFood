"""AIModule. get_inference(): the shopping scan, Gemini when GEMINI_API_KEY is set, else the mock.
get_classifier(): the freshness model in ONNX_MODELS_DIR, or None."""

import logging
from functools import cache
from pathlib import Path

from app.core.config import settings
from app.modules.recognition.domain.ports import FreshnessClassifier, VisionInference
from app.modules.recognition.infrastructure.ai.gemini import GeminiVisionInference
from app.modules.recognition.infrastructure.ai.mock import MockVisionInference
from app.modules.recognition.infrastructure.ai.onnx import OnnxClassifier

log = logging.getLogger(__name__)


@cache
def get_inference() -> VisionInference:
    return GeminiVisionInference(settings.gemini_model) if settings.gemini_api_key else MockVisionInference()


@cache  # one ONNX Runtime session for the whole process
def get_classifier() -> FreshnessClassifier | None:
    """The model of the first classifier_*.json in ONNX_MODELS_DIR (one is installed; older ones sit in backup_r*/)."""
    path = min(Path(settings.onnx_models_dir).glob("classifier_*.json"), default=None) if settings.onnx_models_dir else None
    if path is None:
        return None
    clf = OnnxClassifier(path)
    log.info("Freshness model %s", clf.version)
    return clf
