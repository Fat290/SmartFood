# Recognition / Interfaces

## Overview
The HTTP layer of the recognition context. router.py has the /vision routes of the shopping scan and the freshness tab, the quotas, the background jobs and the work after a confirm (shopping list, live event, shelf life, reminders, crops). schemas.py has the Pydantic request and response models.

Depends on: app.core.events (live household feed); app.core.config (settings); app.core.db (SessionLocal); app.core.deps (session, current user, current household, paging); app.core.exceptions (PayloadTooLarge); app.core.rate_limit (Limit); app.modules.advisory (calculate_predictions, shelf_life, foodkeeper, get_embedder, SqlAdvisoryRepository, remind_now, ZoneAdviceRead); app.modules.identity.infrastructure.models (User); app.modules.inventory (shopping use cases, CatalogItem, Unit, Zone, ADVICE, SQL repositories, entry_read, EntryRead and its limits); app.modules.recognition (application, domain, infrastructure); FastAPI; Pydantic; httpx (fetches the stored photo).

## Interface
- router: APIRouter with prefix /vision, mounted by the app under /api/v1. Every route needs a signed-in user through CurrentUserId; without one, 401. [router.py:router] [router.py:CurrentUserId]
- POST /api/v1/vision/scans: multipart photo upload, returns 202 with the pending ScanRead. 413 over 10 MB, 422 for an unusable image, 429 over a scan limit. [router.py:create_scan]
- GET /api/v1/vision/scans: 200, the user's scan history, newest first. Query limit 1-100 (default 20) and offset from 0. [router.py:list_scans]
- GET /api/v1/vision/scans/{scan_id}: 200, one scan with its detections; clients poll it until done or failed. 404 when it is not the user's scan. [router.py:get_scan]
- POST /api/v1/vision/scans/{scan_id}/confirm: 201 with the created entries; also needs CurrentHouseholdId. 404 unknown scan or detection, 409 already stored, 422 scan not done, spoiled item or invalid body. [router.py:confirm_scan]
- POST /api/v1/vision/by-hand: the shopping tab without a photo (user decision 2026-12-19); body as a confirm, 201 with the created entries, followed by the same shopping-list, shelf-life and reminder work (`_after_store`) and a live "added" event naming them. 422 for an item with an assessment id or a state. [router.py:store_by_hand]
- GET /api/v1/vision/foods?q=: names to offer while a food is typed by hand, at most 8 FoodSuggestionRead (name, catalogue food / category / unit if any, suggested zone, FoodKeeper per zone for food bought today); under 2 letters an empty list. [router.py:find_food_names]
- GET /api/v1/vision/freshness/foods: 200, the foods the freshness model on this server names, the states it tells apart (both empty without a model), guide (the judged square's first share of the shorter side), and smallest (the shortest side the user may drag the frame to, same share). [router.py:list_freshness_foods]
- POST /api/v1/vision/freshness: multipart photo (+ optional `x`, `y`, and `width`, `height` as shares of the photo's width and height, each above 0 and at most 1, grown to `smallest`; left out: the guide square); 200 with FreshnessCheckRead (the food the model named or null for other, its probability, the state or null for other or under 0.7, confidence, every state's probability, hard-coded advice). Nothing is stored. 413 over 10 MB, 422 no model on the server or unusable image. [router.py:check_freshness]
- Quota counters: SCANS per user and SERVER_SCANS for everyone. The freshness check has no daily quota (user decision 2026-12-15), only the per-IP default rate limit; at most inference_concurrency checks run on the CPU at once, the rest wait (_CHECKS). A scan or meal photo is only counted once it decodes: the limits are checked before, spent after. [router.py:SCANS] [router.py:SERVER_SCANS] [router.py:_CHECKS] [router.py:create_scan]
- Scan responses: ScanRead, ScanItemRead, ScanSummaryRead, BoxRead, OpinionRead. [schemas.py:ScanRead] [schemas.py:ScanItemRead] [schemas.py:ScanSummaryRead] [schemas.py:BoxRead] [schemas.py:OpinionRead]
- Freshness models: FreshnessFoodsRead, FreshnessCheckRead, StateProbabilityRead. [schemas.py:FreshnessCheckRead]
- Confirm models: ConfirmRequest with ConfirmItem rows, and ConfirmResponse with inventory EntryRead items. [schemas.py:ConfirmRequest] [schemas.py:ConfirmItem] [schemas.py:ConfirmResponse]

## Invariants
- Scan limits per 24 hours: settings.scan_daily_limit per user (default 30) and settings.scan_server_daily_limit for the whole server (default 200). Both, and one of the server's AI_CALLS, are spent together: a refusal by one uses up none of them. [router.py:SCANS] [router.py:SERVER_SCANS] [router.py:create_scan]
- Both quotas are counted before the photo is read or checked, so a rejected photo still uses a scan. [router.py:create_scan]
- The photo may be at most settings.scan_max_bytes (10 MB). At most one byte more is read to detect a larger one. [router.py:create_scan]
- The photo goes through clean_image, in a thread, before it is stored or sent to a model. [router.py:create_scan]
- The analysis starts in parallel with the photo upload and is cancelled if opening the scan fails. [router.py:create_scan]
- Background jobs open their own database session, because the request's session is closed by then. [router.py:_run] [router.py:_keep_crops]
- Crops of corrected items are kept only when the user's consent_store_crops is on. [router.py:confirm_scan]
- A confirm takes 1 to 50 items, each with at most 50 merged ids. [schemas.py:ConfirmRequest] [schemas.py:ConfirmItem]
- Per confirm item: name 1 to MAX_NAME (100) characters, quantity above 0 and at most MAX_QUANTITY (10,000), category at most 40 characters; quantity defaults to 1. [schemas.py:ConfirmItem]
- The household comes from the signed-in user, never from the request body. [router.py:confirm_scan]
- After the entries are committed, the bought shopping items and the shelf-life predictions are saved in later, separate commits. A failure there does not undo the stored entries. [router.py:_after_store]
- FoodKeeper's date replaces the best-before date only for entries where the user gave none. This relies on entries having the same order and length as body.items (strict zip). [router.py:_after_store]
- Advice text is the fixed ADVICE entry for the state; none when the state is unknown. [router.py:_read]
- The catalogue match is exact and case-insensitive, also after removing a final 'es' or 's'. [router.py:_match]
- Zone advice in a scan is worked out as if the food were fresh and bought today, also for Semi-Fresh and Rotten items; the client must hide the dates for those. [router.py:_read] [schemas.py:ScanItemRead]

## Side Effects
- Background task after an upload: finishes the analysis and saves its result. [router.py:_run]
- Background tasks after a confirm: remind_now for the new entries, and with consent _keep_crops for corrected items. [router.py:confirm_scan] [router.py:_keep_crops]
- HTTP GET of the stored photo (30 s timeout) to cut the crops, which are then saved to photo storage. [router.py:_keep_crops]
- Writes and commits through the use cases: scan tables, inventory entries, bought shopping items and shelf-life predictions. [router.py:create_scan] [router.py:confirm_scan]
- Publishes a live household event with area stock and action scanned, plus the item count. [router.py:confirm_scan]
- Passes an embedder to the shelf-life calculation for food name matching. [router.py:get_embedder]
- In-process quota counters, lost on restart and not shared between processes. [router.py:SCANS] [router.py:SERVER_SCANS]
- Reads settings scan_daily_limit and scan_server_daily_limit at import, scan_max_bytes per request. [router.py:settings]

## Verification
- Run: `cd backend && uv run pytest tests/test_vision.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
