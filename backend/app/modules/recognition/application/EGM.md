# Recognition / Application

## Overview
The scan use cases, all in use_cases.py: open a scan, run the analysis, save its result, read scans, confirm the reviewed items into the inventory, and keep crops of corrected items. They work on the domain ports and repositories only. The router supplies the concrete adapters.

Depends on: app.core.config (settings); app.core.exceptions (Conflict, InvalidInput, NotFound); app.core.gemini (is_overloaded, is_rate_limited); app.modules.inventory.application.use_cases (NewEntry, create_entry); app.modules.inventory.domain (Entry entity; Catalog, Entry and Storage repositories); app.modules.recognition.domain (entities, ports, repositories, rules).

## Interface
- start_scan(scans, storage, user_id, image, mime_type): saves the cleaned photo, creates a pending scan, commits and returns the scan id. [use_cases.py:start_scan]
- analyse(inference, image): runs the inference service inside the shared concurrency slots and under the timeout; returns a list of DetectedFood. [use_cases.py:analyse]
- run_scan(scans, inference, scan_id, analysis): background job that awaits an already started analysis and moves the scan pending -> processing -> done or failed. [use_cases.py:run_scan]
- get_scan(scans, user_id, scan_id): the user's scan, or NotFound (404). [use_cases.py:get_scan]
- list_scans(scans, user_id, limit=20, offset=0): scan summaries of one user. [use_cases.py:list_scans]
- confirm_scan(...): stores the reviewed items as inventory entries; returns the new entries and the (detection id, box) of every corrected detection. [use_cases.py:confirm_scan]
- store_by_hand(...): stores items typed in the shopping tab without a photo, in one transaction; InvalidInput (422) for an empty list, an item with an assessment or merged id, or one with a state. [use_cases.py:store_by_hand]
- store_crops(scans, storage, crops): saves JPEG crops and links each one to its detection. The caller must check consent first. [use_cases.py:store_crops]

## Invariants
- At most settings.inference_concurrency analyses run at once (default 2); later ones wait. The semaphore is per process. [use_cases.py:_SLOTS]
- The timeout (settings.inference_timeout_seconds, default 60) starts only when an analysis gets its slot, not while it queues. [use_cases.py:analyse]
- The photo is saved before the scan row is created, and the pending scan is committed at once, so the background job and polling can see it. [use_cases.py:start_scan]
- Any exception from the analysis ends the scan as failed with a user-readable reason. Rate limit, overload and timeout each have their own message; others name the exception type. [use_cases.py:run_scan]
- Saving the results is inside the try too: a database error rolls back what was stored halfway and ends the scan as failed, never stuck in processing (2026-12-30). [use_cases.py:run_scan]
- fail_interrupted(scans): at start-up (`main.lifespan`, not under tests) every scan still pending or processing lost its job with the old process and is marked failed with INTERRUPTED. One backend process only. [use_cases.py:fail_interrupted]
- Results and the done status are committed together, after the model version row is looked up or created. [use_cases.py:run_scan]
- A scan is always loaded by scan id and user id together. Another user's scan gives NotFound. [use_cases.py:get_scan]
- Confirm works only when the scan is done and the reviewed list is not empty; otherwise InvalidInput (422). [use_cases.py:confirm_scan]
- An item reviewed as Rotten is refused with InvalidInput, which fails the whole request: spoiled food is never stored. [use_cases.py:confirm_scan]
- A detection is stored once: already confirmed when the scan was read, or confirmed by another request after it (a second tap, another tab), gives Conflict (409) and nothing of that request is stored. [use_cases.py:confirm_scan]
- Every assessment id, merged ones included, must belong to this scan, else NotFound (404). [use_cases.py:confirm_scan]
- A detection already confirmed, or used twice in the same request, raises Conflict (409). This is a check on loaded data; the code takes no row lock. [use_cases.py:confirm_scan]
- merged_assessment_ids need the row's own assessment_id. An item without assessment_id is a hand-added item and confirms nothing. [use_cases.py:confirm_scan]
- Merged detections are each confirmed and checked for correction against the one reviewed name and state, but only one inventory entry is created per row. [use_cases.py:confirm_scan]
- All confirmations, corrections and entries are one transaction: create_entry gets commit=False and confirm_scan commits once at the end. [use_cases.py:confirm_scan]
- custom_name is set only when there is no food_item_id. The entry keeps the scan's image_url and the source assessment id. [use_cases.py:confirm_scan]

## Side Effects
- Through ScanRepository: writes ai_scans, ai_model_versions, ai_detections, freshness_assessments and assessment_corrections, and commits. [use_cases.py:run_scan] [use_cases.py:confirm_scan]
- Creates inventory entries through the inventory use case. [use_cases.py:create_entry]
- Saves the photo under a random hex name, and crops in the crops folder under the detection id, through the ImageStorage port. [use_cases.py:start_scan] [use_cases.py:store_crops]
- In-process semaphore shared by all scans of the process. [use_cases.py:_SLOTS]
- Logs the full exception when a scan fails. [use_cases.py:run_scan]
- Reads settings.inference_concurrency at import and settings.inference_timeout_seconds per analysis. [use_cases.py:settings]

## Verification
- Run: `cd backend && uv run pytest tests/test_vision.py tests/test_history.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
