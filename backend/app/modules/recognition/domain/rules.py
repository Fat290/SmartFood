from app.modules.recognition.domain.entities import DetectedFood, Freshness

# Human-in-the-loop threshold for classifier results (rule 1); tune in ML-2.4
LOW_CONFIDENCE = 0.7


def needs_confirmation(item: DetectedFood) -> bool:
    """Rule 1: a low-confidence result, one the classifier did not make, or one the inference service flagged
    (ONNX and Gemini disagree, meat / fish, no state at all) waits for the user."""
    if item.needs_review or item.state_source != "classifier":
        return True
    confidence = min(item.detection_confidence, item.freshness_confidence or 0)
    return confidence < LOW_CONFIDENCE


def is_correction(predicted_name: str, predicted: Freshness | None, name: str, freshness: Freshness | None) -> bool:
    """UC11: did the user change the name or the state the model gave?"""
    return predicted_name.strip().lower() != name.strip().lower() or predicted != freshness
