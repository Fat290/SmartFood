# Inventory / Infrastructure

## Overview
Database and external-service adapters of the inventory context. models.py holds the SQLAlchemy tables for storage, catalogue, stock, freshness history, use/waste logs, the shopping list and the barcode cache. repository.py holds the SQL repositories that turn rows into domain entities. openfoodfacts.py looks up a product by barcode over HTTP. `__init__.py` is empty.

Depends on: app.core.db (Base, UUIDPk, created_at, one_of); app.core.config (settings); app.core.exceptions (Unavailable); app.modules.identity.infrastructure.models (User); app.modules.inventory.domain (entities, rules, reports); Tables of other contexts by foreign key: households, users, freshness_assessments; PostgreSQL through SQLAlchemy async (ARRAY and UUID types); Open Food Facts HTTP API through httpx.

## Interface
- Constants of allowed values, used to build CHECK constraints: STORAGE_TYPES, ENTRY_STATUSES, UNITS, FRESHNESS_LABELS, EVENT_SOURCES, ZONES, SHOPPING_SOURCES. UNITS is also imported by the advisory models and FRESHNESS_LABELS by the recognition models. [models.py:UNITS] [models.py:FRESHNESS_LABELS] [models.py:ZONES] [models.py:SHOPPING_SOURCES]
- StorageLocation, table storage_locations: household_id, name, storage_type (refrigerator, freezer, pantry), description. [models.py:StorageLocation]
- StorageSection, table storage_sections: storage_location_id, name, temperature in Celsius as Numeric(4,1). [models.py:StorageSection]
- FoodCategory, table food_categories: unique name, description. [models.py:FoodCategory]
- FoodItem, table food_items: category_id, unique name, default_unit, freshness_supported, default_shelf_life_days, is_active. [models.py:FoodItem]
- InventoryEntry, table inventory_entries: household_id, user_id (who added it), food_item_id or custom_name, storage_section_id, source_assessment_id, quantity, unit, purchase_date, expiry_date, status, freshness_state, freshness_checked_at. [models.py:InventoryEntry]
- FreshnessEvent, table freshness_events: one row per state set on an entry, with source scan, user or recheck, user_id and recorded_at. [models.py:FreshnessEvent]
- UsageRecord, table usage_records (food eaten), and WasteRecord, table waste_records (food thrown away): entry, user, quantity, unit, reason, recorded_at. [models.py:UsageRecord] [models.py:WasteRecord]
- ShoppingItem, table shopping_items: household_id, user_id (first adder), added_by (array of user ids), category, food_item_id, name, quantity, unit, zone, source, is_done, done_at. [models.py:ShoppingItem]
- BarcodeProduct, table barcode_products: primary key code, name (null means the product is unknown), brand, quantity_text, category, image_url, fetched_at. [models.py:BarcodeProduct]
- lookup(code) asks Open Food Facts for one barcode and returns a BarcodeLookup, with found=False when the product is unknown. [openfoodfacts.py:lookup]
- SqlStorageRepository: list_tree (locations, sections, zone and active item counts), create_default (starter fridge and pantry), owns_section, move_stock (merge one household's stock into another). [repository.py:SqlStorageRepository]
- SqlCatalogRepository: categories, items (active foods, filter by freshness_supported and category), get_item. [repository.py:SqlCatalogRepository]
- SqlEntryRepository: list, get (optional row lock), add, update, delete, add_outcome, add_event, history, outcome_counts, commit. [repository.py:SqlEntryRepository]
- SqlShoppingRepository: list, get, find_open, category_of, names, clear_bought, add, update, delete, commit. [repository.py:SqlShoppingRepository]
- SqlRecordRepository, read only: outcome_rows (use and waste rows of a period), finished_since (foods that ran out), finished_by (foods one person used up and threw away), activity (kitchen feed). [repository.py:SqlRecordRepository]
- SqlBarcodeCache: get (only when fetched_at is not older than fresh_since), save (insert or replace), commit. [repository.py:SqlBarcodeCache]

## Invariants
- Caller commits. Repository writes only flush or execute. Entry, shopping and barcode repositories expose commit; the storage repository has none, so the owner of the session must commit. [repository.py:SqlEntryRepository.commit] [repository.py:SqlShoppingRepository.commit] [repository.py:SqlBarcodeCache.commit] [repository.py:SqlStorageRepository]
- Entry and shopping update and delete filter by id only, with no household check. Call the household-scoped get first. [repository.py:SqlEntryRepository.update] [repository.py:SqlEntryRepository.delete] [repository.py:SqlShoppingRepository.update] [repository.py:SqlShoppingRepository.delete]
- Entry history and add_event also take only an entry id, so the caller must check ownership first. [repository.py:SqlEntryRepository.history] [repository.py:SqlEntryRepository.add_event]
- A read-modify-write of an entry's quantity must use get(lock=True): SELECT FOR UPDATE of inventory_entries only, held until the transaction ends. The lock names that table because Postgres cannot lock the nullable side of an outer join. [repository.py:SqlEntryRepository.get]
- An entry must have a food_item_id or a custom_name, and its quantity can never be below 0. Both are database CHECKs. [models.py:InventoryEntry]
- CHECK constraints limit storage_type, status, unit, freshness_state, event source, shopping source and zone to the constant tuples. A new value needs the tuple and a migration. [models.py:STORAGE_TYPES] [models.py:ENTRY_STATUSES] [models.py:EVENT_SOURCES] [models.py:SHOPPING_SOURCES]
- Freshness states are exactly Fresh, Semi-Fresh and Rotten. A null state on an entry means not assessed. [models.py:FRESHNESS_LABELS] [models.py:InventoryEntry]
- Food category names and food item names are unique. A category that still has food items cannot be deleted (RESTRICT). [models.py:FoodCategory] [models.py:FoodItem]
- Deleting a household, user or section cascades to its entries. Deleting an entry cascades to its freshness events, usage records and waste records. [models.py:InventoryEntry] [models.py:FreshnessEvent] [models.py:UsageRecord] [models.py:WasteRecord]
- Deleting a user keeps freshness events and shopping items with a null user_id, but deletes that user's entries, usage records and waste records. [models.py:FreshnessEvent] [models.py:ShoppingItem] [models.py:UsageRecord]
- move_stock moves entries of every status to the first target section of the same zone, else to the target's first section. The target must have at least one section. [repository.py:SqlStorageRepository.move_stock]
- move_stock moves entries and the shopping list before it deletes the source storage, because those rows would otherwise be lost by cascade. [repository.py:SqlStorageRepository.move_stock]
- list_tree counts only active entries, and omits a location that has no section (inner join). [repository.py:SqlStorageRepository.list_tree]
- A typed custom_name wins over the catalogue name, but the catalogue category wins over custom_category. [repository.py:_name] [repository.py:_entries]
- SqlEntryRepository.list returns rows in no set order; the caller sorts by urgency. The name search is a bound, case-insensitive ILIKE, but % and _ in the query are not escaped. [repository.py:SqlEntryRepository.list]
- Shopping list order is open items first, then bought items by latest done_at, then created_at. The default page is 100. [repository.py:SqlShoppingRepository.list]
- find_open matches only items not bought, by exact name ignoring case, oldest first. [repository.py:SqlShoppingRepository.find_open]
- clear_bought deletes only bought items whose name equals, or is a whole-word start of, a stocked name. Pass lower-case names; an empty set does nothing. [repository.py:SqlShoppingRepository.clear_bought]
- category_of tries the catalogue first, then the household's newest entry with that name. [repository.py:SqlShoppingRepository.category_of]
- outcome_rows uses a half-open period: start is included, end is excluded. Rows come oldest first. [repository.py:SqlRecordRepository.outcome_rows]
- finished_since returns only records of entries that are no longer active. [repository.py:SqlRecordRepository.finished_since]
- history is oldest first and the activity feed is newest first. The feed has no table of its own, so deleting an entry or shopping item removes its lines. [repository.py:SqlEntryRepository.history] [repository.py:SqlRecordRepository.activity]
- Unknown barcodes are cached too, with a null name. A cached row older than fresh_since counts as a miss. [models.py:BarcodeProduct] [repository.py:SqlBarcodeCache.get]
- The Open Food Facts call has an 8 second timeout. A 404, a status other than 1 or an empty name means not found. Other HTTP errors or bad JSON raise Unavailable (503). [openfoodfacts.py:lookup]
- Product text is cut to fit the columns: name 200, brand 120 (first brand only), pack size 60 characters. [openfoodfacts.py:lookup] [models.py:BarcodeProduct]
- Only the barcode is sent to Open Food Facts, with a generic User-Agent and no personal contact details. [openfoodfacts.py:_HEADERS] [openfoodfacts.py:lookup]

## Side Effects
- create_default inserts into storage_locations and storage_sections. [repository.py:SqlStorageRepository.create_default]
- move_stock updates inventory_entries and shopping_items and deletes from storage_locations (sections follow by cascade). [repository.py:SqlStorageRepository.move_stock]
- Entry methods insert, update and delete inventory_entries. add_outcome inserts into usage_records when kind is consumed, else waste_records. add_event inserts into freshness_events. [repository.py:SqlEntryRepository.add] [repository.py:SqlEntryRepository.add_outcome] [repository.py:SqlEntryRepository.add_event]
- Shopping methods insert, update and delete shopping_items. [repository.py:SqlShoppingRepository.add] [repository.py:SqlShoppingRepository.clear_bought]
- save merges a row into barcode_products and resets fetched_at to now. [repository.py:SqlBarcodeCache.save]
- The session is committed only by the explicit commit methods. [repository.py:SqlEntryRepository.commit] [repository.py:SqlShoppingRepository.commit] [repository.py:SqlBarcodeCache.commit]
- Network: GET /api/v2/product/{code}.json on Open Food Facts; the base URL is read from settings.open_food_facts_url. [openfoodfacts.py:lookup]

## Verification
- Run: `cd backend && uv run pytest tests/test_inventory_concurrency.py tests/test_shopping.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
