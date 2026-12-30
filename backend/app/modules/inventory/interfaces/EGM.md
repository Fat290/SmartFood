# Inventory / Interfaces

## Overview
HTTP layer of the inventory context. router.py serves storage, catalogue, stock entries and the summary. shopping_router.py serves the shopping list, waste reports, kitchen activity and barcode lookup. schemas.py holds the Pydantic request and response models. Paths below show the router prefix; app/main.py mounts every router under /api/v1. `__init__.py` is empty.

Depends on: app.core.events (publish); app.core.deps (CurrentHouseholdId, CurrentUserId, PageLimit, PageOffset, SessionDep); app.core.exceptions (InvalidInput); app.modules.advisory.infrastructure.scheduler (remind_now); app.modules.inventory.application (use_cases, shopping); app.modules.inventory.domain (entities, rules, reports); app.modules.inventory.infrastructure (repository, openfoodfacts); FastAPI and Pydantic; Open Food Facts, through the infrastructure lookup.

## Interface
- Routers: storage_router (/storage), catalog_router (/catalog), inventory_router (/inventory), shopping_router (/shopping), reports_router (/inventory) and barcode_router (/catalog). [router.py:storage_router] [router.py:catalog_router] [router.py:inventory_router] [shopping_router.py:shopping_router] [shopping_router.py:reports_router] [shopping_router.py:barcode_router]
- Auth: routes that take CurrentHouseholdId or CurrentUserId need a Bearer token or session cookie, else 401 (unless the dev fallback is on). The three /catalog routes need no login. [router.py:list_locations] [router.py:list_categories] [router.py:list_items] [shopping_router.py:lookup_barcode]
- GET /storage/locations: 200, the household's storage tree with zones and active item counts. Household auth. [router.py:list_locations]
- GET /catalog/categories: 200, all food categories. No auth. [router.py:list_categories]
- GET /catalog/items: 200, active catalogue foods, with optional freshness_supported and category_id filters. No auth. [router.py:list_items]
- GET /inventory/entries: 200, stock with the most urgent first. Filters: storage_section_id, status (default active), q; paging by limit and offset. Household auth. [router.py:list_entries]
- POST /inventory/entries: 201, adds a food. 404 for an unknown section or catalogue food; 422 without a name or food id, or without a unit for a non-catalogue food. Household and user auth. [router.py:create_entry]
- PATCH /inventory/entries/{entry_id}: 200, partial update. 404 for an unknown entry or section; 422 when rechecked is true without a freshness_state, the entry is already consumed or discarded, or a food typed by hand would lose its name. Household and user auth. [router.py:update_entry]
- GET /inventory/entries/{entry_id}/history: 200, states, uses and throw-aways, oldest first. 404 for an unknown entry. Household auth. [router.py:entry_history]
- DELETE /inventory/entries/{entry_id}: 204, removes an entry added by mistake. 404 for an unknown entry. Household and user auth. [router.py:delete_entry]
- POST /inventory/entries/{entry_id}/consume: 200, records eating some or all. 404 for an unknown entry; 422 if it is not active or more is used than is left. Household and user auth. [router.py:consume_entry]
- POST /inventory/entries/{entry_id}/discard: 200, records throwing some or all away. Same errors as consume. Household and user auth. [router.py:discard_entry]
- GET /inventory/summary: 200, counts by state, freshness score, and used vs discarded over 7 and 30 days. Household auth. [router.py:get_summary]
- GET /shopping/items: 200, the shared list, open items first. limit is 1-100 (default 100), with offset. Household auth. [shopping_router.py:list_items]
- POST /shopping/items: 201, adds an item, or adds the amount to an open item of the same name with a unit that converts. 404 for an unknown catalogue food; 422 for a blank name. Household and user auth. [shopping_router.py:add_item]
- PATCH /shopping/items/{item_id}: 200, partial update; is_done marks it bought or not. 404 for an unknown item. Household and user auth. [shopping_router.py:update_item]
- DELETE /shopping/items/{item_id}: 204. 404 for an unknown item. Household and user auth. [shopping_router.py:delete_item]
- GET /shopping/suggestions: 200, foods used up or thrown away in the last 14 days that are not in stock or on the list. Household auth. [shopping_router.py:list_suggestions]
- GET /inventory/report?month=YYYY-MM: 200, the month's waste report; 422 for a badly formed month. Household auth. [shopping_router.py:waste_report]
- GET /inventory/report.csv?month=YYYY-MM: 200, text/csv attachment waste-{month}.csv with every use and waste record; 422 for a badly formed month. Household auth. [shopping_router.py:waste_report_csv]
- GET /inventory/activity: 200, the kitchen feed of the last 7 days (at most 200) and per-person counts over 30 days. Household auth. [shopping_router.py:kitchen_activity]
- GET /catalog/barcode/{code}: 200, with found=false for an unknown product. 422 for a bad format or check digit; 503 when Open Food Facts does not answer. No auth. [shopping_router.py:lookup_barcode]
- entry_read(entry) turns a domain Entry into EntryRead with the advice and day count. The recognition and advisory routers also use it. [router.py:entry_read]
- item_read(repo, item) turns a ShoppingItem into ShoppingItemRead with the adders' names. The advisory ideas router also uses it. [shopping_router.py:item_read]
- Limits MAX_QUANTITY (10,000) and MAX_NAME (100) are shared with the recognition schemas. [schemas.py:MAX_QUANTITY] [schemas.py:MAX_NAME]
- Storage, catalogue and barcode responses: StorageSectionRead, StorageLocationRead, CategoryRead, CatalogItemRead, BarcodeRead. [schemas.py:StorageSectionRead] [schemas.py:StorageLocationRead] [schemas.py:CategoryRead] [schemas.py:CatalogItemRead] [schemas.py:BarcodeRead]
- Entry models: EntryCreate, EntryUpdate and OutcomeRequest for requests; EntryRead, FreshnessEventRead, DayOutcomeRead and SummaryRead for responses. [schemas.py:EntryCreate] [schemas.py:EntryUpdate] [schemas.py:OutcomeRequest] [schemas.py:EntryRead] [schemas.py:FreshnessEventRead] [schemas.py:DayOutcomeRead] [schemas.py:SummaryRead]
- Shopping models: ShoppingItemCreate and ShoppingItemUpdate for requests; ShoppingItemRead and SuggestionRead for responses. [schemas.py:ShoppingItemCreate] [schemas.py:ShoppingItemUpdate] [schemas.py:ShoppingItemRead] [schemas.py:SuggestionRead]
- Report models: WasteReportRead with CategoryOutcomeRead, WastedFoodRead, WeekOutcomeRead and MemberOutcomeRead; KitchenActivityRead with ActivityRead and MemberActivityRead. [schemas.py:WasteReportRead] [schemas.py:CategoryOutcomeRead] [schemas.py:WastedFoodRead] [schemas.py:WeekOutcomeRead] [schemas.py:MemberOutcomeRead] [schemas.py:KitchenActivityRead] [schemas.py:ActivityRead] [schemas.py:MemberActivityRead]

## Invariants
- Every quantity in a request must be above 0 and at most 10,000. [schemas.py:MAX_QUANTITY] [schemas.py:EntryCreate] [schemas.py:EntryUpdate] [schemas.py:OutcomeRequest] [schemas.py:ShoppingItemCreate] [schemas.py:ShoppingItemUpdate]
- An update cannot send null for storage_section_id, quantity or unit (422 "this field cannot be empty"). [schemas.py:EntryUpdate]
- An update cannot set a quantity to 0. Using food up must go through consume or discard, so the status and log are written. [schemas.py:EntryUpdate] [router.py:consume_entry] [router.py:discard_entry]
- Text limits: food names 1-100 characters, custom_category at most 40, outcome reason at most 500. [schemas.py:MAX_NAME] [schemas.py:EntryCreate] [schemas.py:OutcomeRequest]
- The entry list returns 1-500 rows per page (default 500), and the search text is at most 100 characters. [router.py:list_entries]
- Food safety: advice comes from hard-coded rules. days_left comes from the domain rule, which gives null for Semi-Fresh and Rotten. Always build EntryRead through entry_read. [router.py:entry_read] [schemas.py:EntryRead]
- JSON floats are turned into Decimal through str before they reach a use case, so no binary float error is stored. [router.py:create_entry] [router.py:update_entry] [router.py:_outcome] [shopping_router.py:add_item] [shopping_router.py:update_item]
- Ownership: the household id always comes from the caller's login, never from the request. Another household's entry or item gives 404. [router.py:update_entry] [router.py:delete_entry] [shopping_router.py:update_item]
- An entry PATCH applies every field sent, also an explicit null, which clears a nullable field. A shopping PATCH ignores nulls, so it cannot clear a field. [router.py:update_entry] [shopping_router.py:update_item]
- rechecked is taken out of the changes and passed separately, because it is not a column. [router.py:update_entry]
- Fields of EntryCreate must match the NewEntry dataclass, because the body is unpacked straight into it. [router.py:create_entry] [schemas.py:EntryCreate]
- Live events are published only after the use case has committed the change. [router.py:create_entry] [router.py:_outcome] [shopping_router.py:add_item]
- Adding a food by hand also removes the matching bought items from the shopping list. This is a second commit after the entry's own. [router.py:create_entry]
- An update triggers a reminder check only when freshness_state or expiry_date was sent. Consume and discard never do. [router.py:update_entry] [router.py:_outcome]
- month must match YYYY-MM with a month from 01 to 12. [shopping_router.py:Month]
- CSV cells with user text (food, category, reason, person) that start with = + - @ tab or CR get a leading apostrophe, to stop formula injection. [shopping_router.py:_cell] [shopping_router.py:waste_report_csv]
- The CSV starts with a UTF-8 BOM so Excel shows Vietnamese names. [shopping_router.py:waste_report_csv]
- A barcode must be 8-14 digits and pass the GTIN check digit before the cache or network is used. [shopping_router.py:lookup_barcode]
- A shopping item with no category is shown as Other. Adders whose user no longer exists are left out. [shopping_router.py:_read_all]

## Side Effects
- Entry routes write and commit inventory_entries. Create and update also write freshness_events when a state is set. [router.py:create_entry] [router.py:update_entry] [router.py:delete_entry]
- Consume writes usage_records and discard writes waste_records; both also update the entry's quantity and status, and commit. [router.py:consume_entry] [router.py:discard_entry]
- Creating an entry can delete rows from shopping_items. [router.py:create_entry]
- Shopping routes write and commit shopping_items. [shopping_router.py:add_item] [shopping_router.py:update_item] [shopping_router.py:delete_item]
- Publishes in-process household events in area stock: added, updated, removed, used, discarded. [router.py:create_entry] [router.py:update_entry] [router.py:delete_entry] [router.py:_outcome]
- Publishes in-process household events in area shopping: added, bought, unbought, updated, removed. [shopping_router.py:add_item] [shopping_router.py:update_item] [shopping_router.py:delete_item]
- Background task remind_now runs after the response for a new entry, or one whose state or date was sent. [router.py:create_entry] [router.py:update_entry]
- Barcode lookup calls Open Food Facts when there is no cached row from the last 30 days, then writes and commits barcode_products. This GET therefore writes. [shopping_router.py:lookup_barcode]
- Reads the server clock: date.today() for day counts, summary and suggestions, and the local time for tick-off, activity and cache age. [router.py:entry_read] [router.py:get_summary] [shopping_router.py:list_suggestions] [shopping_router.py:_now]

## Verification
- Run: `cd backend && uv run pytest tests/test_api_flow.py tests/test_shopping.py tests/test_security.py tests/test_limits.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
