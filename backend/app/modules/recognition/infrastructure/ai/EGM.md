# Recognition / Infrastructure / AI

## Overview
The models behind the two scan tabs (user decision 2026-12-15). The shopping scan is one Gemini call (gemini.py, prompts.py), or the mock when no Gemini key is set (mock.py). The freshness tab runs an ONNX classifier (onnx.py). `__init__.py` builds both from the settings. YOLO and the Gemini cross-check were removed; they are in git history before 2026-12-15.

Depends on: app.core.config (settings); app.core.gemini (client, ask_json); app.modules.recognition.domain (entities, ports); onnxruntime; numpy; Pillow; Pydantic.

## Interface
- get_inference() -> VisionInference: Gemini when gemini_api_key is set, else the mock. Cached for the process. [__init__.py:get_inference]
- get_classifier(group) -> FreshnessClassifier | None: the OnnxClassifier of the first `classifier_meatfish_*.json` (meat) or of the first other `classifier_*.json` (produce) in onnx_models_dir (older models sit in backup_r*/, which is not searched). None without one. Cached for the process. [__init__.py:get_classifier]
- GeminiVisionInference(model): analyse(image) does the shopping scan in one Gemini call. task_type is vision_llm. [gemini.py:GeminiVisionInference]
- to_detections(scan): turns the Gemini reply into DetectedFood items with no freshness. [gemini.py:to_detections]
- MockVisionInference: the four items of the app's sample photo, after 1.5 s, with no freshness. model is mock. [mock.py:MockVisionInference]
- OnnxClassifier(manifest): the two-output model of notebook 03b; version, foods, states; classify(crop) returns the food it names (None for other: the model says other, or its top food is under the manifest's other_threshold), that food's probability, and the calibrated probability of every state. [onnx.py:OnnxClassifier]
- softmax(logits, temperature): the calibrated probabilities, as `decide` in notebook 03b. [onnx.py:softmax]
- Reply schemas: GeminiItem and GeminiScan. CATEGORIES lists the seven food categories. [prompts.py:GeminiItem] [prompts.py:GeminiScan] [prompts.py:CATEGORIES]

## Invariants
- The shopping scan never judges freshness: the prompt does not ask for it and every item has freshness None. [prompts.py:PROMPT] [gemini.py:to_detections]
- A Gemini box that is malformed (not 4 values, or no area) or has an empty name is dropped. Confidences are clamped to 0..1. [gemini.py:_box] [gemini.py:to_detections]
- The prompt forbids advice, storage tips, recipes and day counts (rule 4.1). [prompts.py:PROMPT]
- choose returns Fresh only when p(Fresh) is at least the manifest's fresh_threshold; otherwise the next most likely state. [onnx.py:choose]
- The classifier resizes the crop to the manifest's input size and normalises it with the manifest's mean and std, like the notebook. [onnx.py:OnnxClassifier.classify]
- Without a classifier file the freshness tab offers nothing; produce and meat each have their own model, and one never stands in for the other. [__init__.py:get_classifier]
- classify is CPU-bound: callers run it in a thread. [onnx.py:OnnxClassifier.classify]

## Side Effects
- Network calls to Google Gemini through app.core.gemini: one per shopping scan. [gemini.py:GeminiVisionInference.analyse]
- Reads classifier_*.json and the ONNX file it names. [__init__.py:get_classifier] [onnx.py:OnnxClassifier]
- Reads settings gemini_api_key, gemini_model and onnx_models_dir. [__init__.py:get_inference] [__init__.py:get_classifier]
- Logs the version of the loaded model. [__init__.py:get_classifier]

## Verification
- Run: `cd backend && uv run pytest tests/test_vision.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to. The real-model test needs ml/models_onnx and the FoodClass2 photos; it is skipped without them.
