# ML & Computer Vision Rules (`/ml`)

## 1. Two-Stage Pipeline & Class Mapping
- **Architecture**: Input Image -> YOLO11 (bbox + food class) -> Crop ROI -> Freshness Classifier (`Fresh`, `Semi-Fresh`, `Rotten`). Never put freshness states into YOLO labels.
- **YOLO scope**: detect ALL food/ingredient classes — train on all 120 Roboflow v4 classes, no class filtering, preserve Roboflow's original train/valid/test split.
- **Freshness routing** (Roboflow class -> AgriFreshNET food; only these go through the freshness classifier, saved as `freshness_routing.json` and in `manifest.json`):
  - `Brinjal` (id 19) -> `eggplant`, `Bitter Gourd` (id 14) -> `bittermelon`
  - `Banana` (8), `Cucumber` (42), `Orange` (76), `Papaya` (80), `Tomato` (108) -> lowercase name.
  - Other classes -> backend fallback (no classifier).
  - `Pineapple`: not in Roboflow v4 and excluded from the classifier.
  - Look-alike classes (`Green Brinjal`, `Tree Tomato -Rukh Tamatar-`, other gourds) are NOT routed → fallback (user decision 2026-11-11).
  - `Orange` has only 3 boxes in Roboflow v4 → notebook 01 cell `04b` merges COCO 2017 images containing orange (≤400 train from train2017; val2017 split half valid / half test). Only 5 COCO classes are mapped onto existing Roboflow ids (orange, banana, apple, broccoli, carrot); no new classes; images containing sandwich/hot dog/pizza/donut/cake are dropped.

## 2. AgriFreshNET Preparation
- Parse folder names into `(food_type, state)`, normalize whitespace/casing, and strip `(days)` ranges into metadata only (never map states to fixed days).
- Deduplicate via perceptual hash (pHash) or embeddings and perform **group-aware splitting** so near-duplicate or same-object images stay in the same split.
- Simulate imperfect YOLO crops during classifier training (via YOLO crop extraction or random bbox padding/shift/scale jitter).

## 3. Training, Evaluation & ONNX Export
- **Detection**: Baseline `yolo11s.pt` (compare with `yolov8s.pt`, `imgsz=640`, `close_mosaic` in final epochs). Report mAP50, mAP50-95, per-class AP, PR curves, Confusion Matrix, and domain-shift on self-captured fridge photos.
- **Classification**: Compare `EfficientNet-B0` (baseline) vs `ResNet18` & `MobileNetV3` (224x224, 2-stage freeze/unfreeze transfer learning, AdamW, cosine warmup, AMP, early stopping on validation **Macro F1**).
- **Color Preservation**: Use only mild brightness/contrast jitter; NEVER apply strong HSV/color distortion because discoloration is the primary freshness signal.
- **Metrics & Calibration**: Compare Cross-Entropy vs Ordinal Loss (**CORAL**); report **Macro F1** (primary), Quadratic Weighted Kappa (QWK), **ECE + Temperature Scaling**, **Grad-CAM**, and FruQ-DB cross-check.
- **Data Integrity**: Never fabricate dataset counts, split sizes, or metrics. Clearly distinguish verified script outputs from unverified assumptions in `@MEMORY.md`.
- **Serving Output**: Export best weights to `ml/models_onnx/` with a `manifest.json` (version, seed, dataset hash, metrics).