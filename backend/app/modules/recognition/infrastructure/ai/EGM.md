# Recognition / Infrastructure / AI

## Overview
The inference services behind the VisionInference port. `__init__.py` picks one from the settings. tiered.py runs ONNX first and then a Gemini cross-check, onnx.py holds the YOLO detector and the freshness classifier, and gemini.py makes the Gemini calls with the prompts and reply schemas of prompts.py. mock.py is the offline stand-in.

Depends on: app.core.config (settings); app.core.gemini (client, ask_json); app.modules.recognition.domain (entities, ports); app.modules.recognition.infrastructure.images (crop); Google Gemini API (external service); ONNX Runtime; NumPy; Pillow; Pydantic; ONNX model folder named by onnx_models_dir (ml/models_onnx).

## Interface
- get_inference() -> VisionInference: the tiered pipeline if its models load, else Gemini alone, else the mock. Cached for the process. `[__init__.py:get_inference]`
- GeminiVisionInference(model): analyse(image) does the whole scan in one Gemini call; cross_check(image, boxes) is the second opinion on ONNX boxes. task_type is vision_llm. [gemini.py:GeminiVisionInference]
- to_detections(scan): turns a GeminiScan into DetectedFood items with state_source vision_llm. [gemini.py:to_detections]
- MockVisionInference: waits 1.5 s, then returns four fixed items (Basil, Lemon, Orange, Tomato) for any photo; model name is mock. [mock.py:MockVisionInference]
- YoloDetector(path, conf=0.25, iou=0.7, tiles=True): Tier 1 detector. Class names and input size come from the ONNX metadata. [onnx.py:YoloDetector]
- OnnxClassifier(manifest): Tier 2 freshness classifier of one branch, set up from its classifier_\<branch>.json file. [onnx.py:OnnxClassifier]
- Detection helpers: letterbox, nms, candidates, views, touches_inner_edge, merge_views. decode is a single-view version that YoloDetector.detect does not call. [onnx.py:letterbox] [onnx.py:nms] [onnx.py:candidates] [onnx.py:views] [onnx.py:touches_inner_edge] [onnx.py:merge_views] [onnx.py:decode]
- Classifier helpers: probabilities (temperature scaling; softmax or coral output) and choose (the state to show). [onnx.py:probabilities] [onnx.py:choose]
- PROMPT asks Gemini to list every distinct food in the photo with a plain singular name, a tight 0-1000 box, the visible state by fixed criteria (Fresh, Semi-Fresh, Rotten, Not assessable) and honest confidences; empty list if no food. [prompts.py:PROMPT]
- CHECK_PROMPT asks Gemini, for each listed detector box: is the label right (a broader label counts as right), the specific name, its own visible state, confidences, and whether to keep the box; then to list foods no box covers. [prompts.py:CHECK_PROMPT]
- Reply schemas: GeminiItem and GeminiScan for a full scan, CheckedItem and CrossCheck (checked, missed) for the cross-check. [prompts.py:GeminiItem] [prompts.py:GeminiScan] [prompts.py:CheckedItem] [prompts.py:CrossCheck]
- Constants: CATEGORIES lists the seven food categories; NOT_ASSESSABLE is the label turned into no state. [prompts.py:CATEGORIES] [prompts.py:NOT_ASSESSABLE]
- TieredVisionInference: analyse(image) runs ONNX, then the optional cross-check, then merge. model is 'yolo11s_fresh \<version>', task_type is detection. [tiered.py:TieredVisionInference]
- load_tiered(models_dir, checker, check_timeout): builds the pipeline from manifest.json, the routing file and classifier_*.json; None when manifest.json is missing. [tiered.py:load_tiered]
- merge(found, check, judge): pure function that combines the ONNX items (OnnxItem) and the Gemini answers into DetectedFood items. [tiered.py:merge] [tiered.py:OnnxItem]

## Invariants
- get_inference is cached, so ONNX sessions load once per process and setting changes need a restart. `[__init__.py:get_inference]`
- Both prompts forbid advice, storage tips, recipes and shelf-life figures: the model reports only what it sees. [prompts.py:PROMPT] [prompts.py:CHECK_PROMPT]
- A Gemini box must have 4 values; they are clamped to 0-1000 and scaled to 0-1. Malformed or empty boxes and blank names are dropped; confidences are clamped to 0..1. [gemini.py:_box] [gemini.py:to_detections]
- 'Not assessable' becomes freshness None and no freshness confidence. [gemini.py:to_detections]
- In cross_check the box id is the index in the given list, and merge matches the answers by that index: do not reorder the list in between. [gemini.py:GeminiVisionInference.cross_check] [tiered.py:merge]
- At most 30 ONNX boxes per photo, highest score first. [onnx.py:MAX_BOXES]
- The detector runs on the full photo plus four corner tiles of 60% x 60%. A tile box within 2% of an inner tile edge is dropped as a cut-off part. [onnx.py:TILE] [onnx.py:EDGE] [onnx.py:YoloDetector.detect]
- NMS ignores the class, so one physical item keeps one box. A box 85% or more inside a kept, higher-scoring box of another view is also dropped. [onnx.py:merge_views]
- The detector expects an upright photo: the EXIF rotation is not applied here. [onnx.py:YoloDetector.detect]
- Fresh is shown only when its probability reaches the manifest's fresh_threshold (default 0); otherwise the next most likely state is used. [onnx.py:choose]
- The classifier flags a result for review under the manifest's hitl_threshold, or always when always_confirm is set. [onnx.py:OnnxClassifier.classify]
- In the tiered pipeline only the produce classifier judges freshness. Other foods get no state, and Gemini's state is never used as the final state. [tiered.py:PRODUCE] [tiered.py:merge]
- When Gemini says the box holds another food, the classifier's state is dropped, and judged again only if Gemini's name (with ALIASES) routes to the produce classifier. [tiered.py:merge] [tiered.py:TieredVisionInference._judge] [tiered.py:ALIASES]
- Gemini's name wins over the YOLO class name; both opinions are kept. [tiered.py:merge]
- disagree is set when Gemini names another food, or when both states exist and differ. [tiered.py:merge]
- An item needs review when there is no Gemini answer, keep is false, the models disagree, it is meat or fish, the classifier is under its threshold, or it has no state. Foods only Gemini saw always need review. [tiered.py:merge]
- The box threshold is 0.15 with the cross-check and 0.25 without. A box Gemini rejects (keep false) is removed when it holds no food (label wrong and category Other), whatever its confidence; a duplicate only when its confidence is under 0.25. [tiered.py:DETECT_CONF_ALONE] [tiered.py:DETECT_CONF_CHECKED] [tiered.py:merge]
- If the cross-check fails for any reason, the scan still succeeds with the ONNX boxes of 0.25 or more, and every item needs review. [tiered.py:TieredVisionInference.analyse]
- The cross-check budget is 80% of the scan timeout, split into two tries of half each. Only a timeout triggers the second try. `[__init__.py:get_inference]` [tiered.py:TieredVisionInference._cross_check]
- ONNX inference and merge (which may classify again) run in threads, off the event loop. [tiered.py:TieredVisionInference.analyse]
- A YOLO label missing from the routing file goes to llm_fallback and gets no classifier state. [tiered.py:TieredVisionInference._onnx]
- A missing produce classifier leaves items without a state. The load_tiered docstring still says Gemini judges them, but merge does not do that. [tiered.py:merge] [tiered.py:load_tiered]

## Side Effects
- Network calls to Google Gemini through app.core.gemini: one per Gemini-only scan; one or two cross-checks per tiered scan. [gemini.py:GeminiVisionInference._ask] [tiered.py:TieredVisionInference._cross_check]
- Reads the model files: manifest.json, the routing file, classifier_*.json and the ONNX files. [tiered.py:load_tiered] [onnx.py:OnnxClassifier]
- Keeps the ONNX Runtime sessions (CPU provider) in process memory. [onnx.py:_session] `[__init__.py:get_inference]`
- Reads settings gemini_api_key, gemini_model, scan_cross_check, onnx_models_dir and inference_timeout_seconds. `[__init__.py:get_inference]`
- Logs the loaded model versions, a missing manifest, and slow or failed cross-checks. [tiered.py:log]

## Verification
- Run: `cd backend && uv run pytest tests/test_vision.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
