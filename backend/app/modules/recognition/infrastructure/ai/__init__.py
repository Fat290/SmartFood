"""AIModule: the inference services behind the VisionInference port. get_inference() picks one from the settings:
the tiered ONNX + Gemini pipeline when ONNX_MODELS_DIR holds the models, else Gemini alone, else the mock."""

from functools import cache
from pathlib import Path

from app.core.config import settings
from app.modules.recognition.domain.ports import VisionInference
from app.modules.recognition.infrastructure.ai.gemini import GeminiVisionInference
from app.modules.recognition.infrastructure.ai.mock import MockVisionInference
from app.modules.recognition.infrastructure.ai.tiered import load_tiered


@cache  # one ONNX Runtime session per model for the whole process, not one per scan
def get_inference() -> VisionInference:
    gemini = GeminiVisionInference(settings.gemini_model) if settings.gemini_api_key else None
    # The cross-check gets most of the scan's time budget; ONNX itself takes well under a second
    checker = gemini if settings.scan_cross_check else None
    tiered = load_tiered(Path(settings.onnx_models_dir), checker, settings.inference_timeout_seconds * 0.8) if settings.onnx_models_dir else None
    return tiered or gemini or MockVisionInference()
