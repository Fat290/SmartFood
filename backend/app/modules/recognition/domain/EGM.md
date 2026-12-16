# Recognition / Domain

## Overview
The pure core of the recognition context. entities.py holds frozen dataclasses and literal types. ports.py holds the AI and photo storage protocols, and repositories.py the persistence protocol. rules.py decides when the user must confirm and what counts as a correction. freshness.py holds the freshness tab's rules.

Depends on: the Python standard library only.

## Interface
- Literal types: Freshness (Fresh, Semi-Fresh, Rotten), ScanStatus (pending, processing, done, failed), StateSource (classifier, vision_llm, user). [entities.py:Freshness] [entities.py:ScanStatus] [entities.py:StateSource]
- Box: x, y, width, height, normalised to 0..1 of the image, top-left origin. [entities.py:Box]
- Opinion: the name and state one model gave, kept so the review screen can show both models. [entities.py:Opinion]
- DetectedFood: one item from an inference service, with confidences, state source, both opinions, needs_review and disagree. [entities.py:DetectedFood]
- Scan and ScanItem: a stored scan and its saved detections, with needs_confirmation and is_confirmed. [entities.py:Scan] [entities.py:ScanItem]
- ScanSummary: id, image URL, status, item count and time, for the history list. [entities.py:ScanSummary]
- ReviewedItem: what the user approved. assessment_id None means added by hand; merged_assessment_ids are other detections shown as the same row. [entities.py:ReviewedItem]
- VisionInference port: attributes model and task_type, async method analyse(image) -> list[DetectedFood]. [ports.py:VisionInference]
- FreshnessClassifier port: version, classes; classify(crop) -> (the state it chooses, the probability of every state). [ports.py:FreshnessClassifier]
- freshness.py: GUIDE (0.7, the judged square's first side as a share of the shorter side), SMALLEST (0.3, the shortest side the user may drag the frame to), FreshnessCheck, and judge(food, food_confidence, probabilities, model), which takes the most likely state and drops it for other (food None) or under 0.7. [freshness.py:GUIDE] [freshness.py:judge]
- ImageStorage port: async save(data, filename, content_type, folder='scans') -> URL, and async delete(url). [ports.py:ImageStorage]
- ScanRepository port: create, set_status, model_version, save_results, get, list, confirm, set_crop, commit. [repositories.py:ScanRepository]
- needs_confirmation(item): must the user confirm this result? [rules.py:needs_confirmation]
- is_correction(predicted_name, predicted, name, freshness): did the user change the model's name or state? [rules.py:is_correction]
- LOW_CONFIDENCE = 0.7, the human-in-the-loop threshold. [rules.py:LOW_CONFIDENCE]

## Invariants
- Every entity is an immutable (frozen) dataclass. [entities.py:DetectedFood]
- freshness None means the state was not judged; it does not mean Fresh. [entities.py:DetectedFood]
- Any item flagged needs_review, or whose state did not come from the classifier, always needs confirmation. [rules.py:needs_confirmation]
- A classifier result needs confirmation when the lower of its detection and freshness confidence is under 0.7. A missing freshness confidence counts as 0. [rules.py:needs_confirmation]
- Names are compared trimmed and case-insensitive for a correction; any change of state, also to or from None, counts. [rules.py:is_correction]
- classify is synchronous and CPU-bound; the port contract says to call it in a thread. [ports.py:FreshnessClassifier]
- ImageStorage.delete must leave a URL it does not know alone. [ports.py:ImageStorage.delete]

## Side Effects
- None

## Verification
- Run: `cd backend && uv run pytest tests/test_vision.py tests/test_history.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
