"""AIModule: the inference services behind the VisionInference port. get_inference() picks one from the settings."""

from app.core.config import settings
from app.modules.recognition.domain.ports import VisionInference
from app.modules.recognition.infrastructure.ai.gemini import GeminiVisionInference
from app.modules.recognition.infrastructure.ai.mock import MockVisionInference


def get_inference() -> VisionInference:
    if settings.gemini_api_key:
        return GeminiVisionInference(settings.gemini_model)
    return MockVisionInference()
