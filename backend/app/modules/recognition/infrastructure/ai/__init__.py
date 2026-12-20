"""AIModule. get_inference(): the shopping scan, Gemini when GEMINI_API_KEY is set, else the mock.
get_classifier(group): the freshness model of a group (produce, meat) in ONNX_MODELS_DIR, or None."""

import logging
from functools import cache
from pathlib import Path

from app.core.config import settings
from app.modules.recognition.domain.freshness import Group
from app.modules.recognition.domain.ports import FreshnessClassifier, VisionInference
from app.modules.recognition.infrastructure.ai.gemini import GeminiVisionInference
from app.modules.recognition.infrastructure.ai.mock import MockVisionInference
from app.modules.recognition.infrastructure.ai.onnx import OnnxClassifier

log = logging.getLogger(__name__)


@cache
def get_inference() -> VisionInference:
    return GeminiVisionInference(settings.gemini_model) if settings.gemini_api_key else MockVisionInference()


MEAT_MANIFEST = "classifier_meatfish_*.json"  # notebook 03c; every other classifier_*.json is a produce model


@cache  # one ONNX Runtime session per group for the whole process
def get_classifier(group: Group = "produce") -> FreshnessClassifier | None:
    """The group's model: the first classifier_meatfish_*.json in ONNX_MODELS_DIR for meat, the first other
    classifier_*.json for produce (one of each is installed; older ones sit in backup_r*/)."""
    found = Path(settings.onnx_models_dir).glob("classifier_*.json") if settings.onnx_models_dir else []
    path = min((p for p in found if p.match(MEAT_MANIFEST) == (group == "meat")), default=None)
    if path is None:
        return None
    clf = OnnxClassifier(path)
    log.info("Freshness model for %s: %s", group, clf.version)
    return clf
