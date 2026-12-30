# Recognition / Infrastructure

## Overview
Adapters for the recognition domain, without the AI part. images.py cleans uploads and cuts crops. models.py defines the ORM tables and repository.py implements ScanRepository on them. storage.py keeps photos in Cloudinary or on the local disk; the identity and advisory modules reuse it too.

Depends on: app.core.config (settings); app.core.db (Base, UUIDPk, created_at, one_of); app.core.exceptions (InvalidInput); app.modules.inventory.infrastructure.models (FRESHNESS_LABELS); app.modules.recognition.domain (entities, ports, rules); users table (foreign keys); SQLAlchemy / PostgreSQL; Pillow; Cloudinary (SDK and service).

## Interface
- clean_image(data) -> (JPEG bytes, 'image/jpeg'): validates, rotates, strips metadata and shrinks an upload. Also used by the meals and cook routers. [images.py:clean_image]
- crop(image, box, pad=0.05) -> JPEG bytes of one detection, the box grown by 5% of its size on each side. [images.py:crop]
- square(image, side) -> JPEG bytes of the middle of a photo, for the profile picture. [images.py:square]
- framed(image, share, x=0.5, y=0.5, width=None, height=None, smallest=0) -> JPEG bytes of the frame the freshness tab judges, centred on (x, y) as shares of the photo and moved back inside it: `width` x `height` shares of the photo (each side at least `smallest` of the shorter side), or a square of `share` of the shorter side; a rectangle is padded to a square in its own mean colour, so the model does not squash it. [images.py:framed]
- Limits: ALLOWED (JPEG, PNG, WEBP), MAX_SIDE = 1920, MAX_PIXELS = 50,000,000. [images.py:ALLOWED] [images.py:MAX_SIDE] [images.py:MAX_PIXELS]
- AIModelVersion, table ai_model_versions: name, task_type, version_tag, is_active. [models.py:AIModelVersion]
- AIScan, table ai_scans: user_id, image_url, scan_status, model_version_id, error_message, created_at. [models.py:AIScan]
- AIDetection, table ai_detections: scan_id, crop_image_url, bbox_x / bbox_y / bbox_width / bbox_height, detection_confidence. [models.py:AIDetection]
- FreshnessAssessment, table freshness_assessments: detection_id, predicted name and category, freshness_label, confidences, state_source, needs_confirmation, is_confirmed, the detector and llm opinions, models_disagree. [models.py:FreshnessAssessment]
- AssessmentCorrection, table assessment_corrections: assessment_id, user_id, old and new food name, old and new freshness label. [models.py:AssessmentCorrection]
- Allowed values: TASK_TYPES, SCAN_STATUSES, STATE_SOURCES. [models.py:TASK_TYPES] [models.py:SCAN_STATUSES] [models.py:STATE_SOURCES]
- SqlScanRepository(session): SQLAlchemy implementation of ScanRepository. [repository.py:SqlScanRepository]
- get_storage() -> ImageStorage: Cloudinary when settings.cloudinary_url is set, else local files. [storage.py:get_storage]
- CloudinaryImageStorage(url) and LocalImageStorage(directory, base_url): each has save and delete. [storage.py:CloudinaryImageStorage] [storage.py:LocalImageStorage]
- Subdirectory `ai`: [./ai/EGM.md](./ai/EGM.md) - the shopping scan (Gemini, mock) and the freshness classifiers (ONNX)

## Invariants
- The image format is read from the bytes, never from the client's content type. Other formats and unreadable files raise InvalidInput (422). [images.py:clean_image]
- The 50 million pixel check runs on the header, before the pixels are decoded, to stop decompression bombs. [images.py:clean_image]
- The output is always a new RGB JPEG (quality 88, longest side at most 1920) with the EXIF rotation applied and no metadata. Store or send only this output. [images.py:clean_image]
- A padded crop box is clamped to the photo. [images.py:crop]
- clean_image is CPU-bound and must be called in a thread. [images.py:clean_image]
- CHECK constraints limit task_type, scan_status, state_source and all freshness labels to their allowed values, and detection_confidence to 0..1. [models.py:FreshnessAssessment] [models.py:AIScan] [models.py:AIDetection] [models.py:AIModelVersion]
- A model version is unique by (name, version_tag). [models.py:uq_ai_model_versions_name_version]
- Deleting a user cascades to scans and corrections; deleting a scan cascades to detections, then assessments, then corrections. Deleting a model version only sets the reference to NULL. [models.py:AIScan] [models.py:AIDetection] [models.py:FreshnessAssessment] [models.py:AssessmentCorrection]
- Text limits: food names 120 characters, category 40, model name 80, version tag 40. [models.py:FreshnessAssessment] [models.py:AIModelVersion]
- Repository methods only flush or execute; nothing is kept until the caller calls commit. [repository.py:SqlScanRepository.commit]
- model_version stores the model name as both name and version_tag, so that name must fit 40 characters. It looks up first, then inserts, with no conflict handling. [repository.py:SqlScanRepository.model_version]
- save_results writes one detection plus one assessment per item, computes needs_confirmation from the domain rule, and leaves crop_image_url empty. [repository.py:SqlScanRepository.save_results]
- get filters on scan id and user id. Items are ordered by bbox_x, left to right. [repository.py:SqlScanRepository.get]
- list returns only the user's scans, newest first. [repository.py:SqlScanRepository.list]
- confirm sets is_confirmed only where it is still false and returns False when it was already set (another request came first); it adds a correction row only when the name or state changed. The predicted values on the assessment are not overwritten. It does no ownership check: the caller must check. [repository.py:SqlScanRepository.confirm]
- set_status always overwrites error_message, so a call without an error clears it. [repository.py:SqlScanRepository.set_status]
- A CLOUDINARY_URL without the cloudinary scheme, key, secret or cloud name raises ValueError. [storage.py:CloudinaryImageStorage]
- Cloudinary delete also clears the delivery cache (invalidate), or a deleted photo would stay readable at its URL. It ignores a URL without /sfg/ in its path. [storage.py:CloudinaryImageStorage.delete]
- Local delete ignores URLs outside its base URL and never removes a file outside the media folder. A missing file is not an error. [storage.py:LocalImageStorage.delete]

## Side Effects
- Reads and writes ai_model_versions, ai_scans, ai_detections, freshness_assessments and assessment_corrections; commits only in commit. [repository.py:SqlScanRepository]
- Network calls to Cloudinary (upload and destroy, in a thread). Files go to the folder sfg/\<folder>. [storage.py:CloudinaryImageStorage.save] [storage.py:CloudinaryImageStorage.delete]
- Creating CloudinaryImageStorage sets the SDK's global configuration. [storage.py:CloudinaryImageStorage]
- Writes and deletes files under settings.media_dir; the returned URLs are \<public_base_url>/media/\<folder>/\<file>. [storage.py:LocalImageStorage.save] [storage.py:LocalImageStorage.delete]
- Reads settings cloudinary_url, media_dir and public_base_url. [storage.py:get_storage]

## Verification
- Run: `cd backend && uv run pytest tests/test_vision.py tests/test_history.py tests/test_limits.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
