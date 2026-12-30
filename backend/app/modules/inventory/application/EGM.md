# Inventory / Application

## Overview
Use cases of the inventory context, written as async functions that receive repository ports as arguments. use_cases.py covers storage, catalogue, stock entries, freshness history, used/discarded outcomes and the dashboard summary. shopping.py covers the shared shopping list, shopping suggestions, the waste report, the kitchen activity feed and the cached barcode lookup.

Depends on: app.core.exceptions (InvalidInput, NotFound); app.modules.inventory.domain (entities, reports, repositories, rules, shopping); An injected product lookup callable (ProductLookup); no external service is imported here.

## Interface
- NewEntry is the frozen input for a new stock entry. Only storage_section_id and quantity are required; source_assessment_id links it to the AI assessment it came from. [use_cases.py:NewEntry]
- list_storage, list_categories and list_catalog_items are thin reads of the storage tree and the catalogue. Catalogue items filter by freshness_supported and category_id. [use_cases.py:list_storage] [use_cases.py:list_categories] [use_cases.py:list_catalog_items]
- list_entries returns stock in urgency order, with section, status (default active), text query, limit and offset. [use_cases.py:list_entries]
- create_entry adds one stock entry and returns it. Pass commit=False to add several in one transaction. [use_cases.py:create_entry]
- update_entry applies a partial change dict and returns the entry. rechecked=True records a confirmed re-check. [use_cases.py:update_entry]
- delete_entry removes an entry; history returns its freshness events. Both check household ownership first. [use_cases.py:delete_entry] [use_cases.py:history]
- take_outcome takes part or all of an entry as consumed or discarded, without committing, and returns the entry as it was before. [use_cases.py:take_outcome]
- record_outcome is take_outcome for a single food: it commits and returns the updated entry. [use_cases.py:record_outcome]
- summary returns active item counts per state, the expiring-soon count, the freshness score, and used/discarded counts for the last 7 and 30 days. [use_cases.py:summary]
- list_items, add_item, update_item and delete_item manage the household's shared shopping list. list_items defaults to limit 100, offset 0. [shopping.py:list_items] [shopping.py:add_item] [shopping.py:update_item] [shopping.py:delete_item]
- clear_bought removes bought shopping items whose food was just stocked, given a set of names. [shopping.py:clear_bought]
- suggestions returns foods finished in the last 14 days that are neither in stock nor open on the list. [shopping.py:suggestions]
- waste_report takes a month string and returns the report plus the raw outcome rows. [shopping.py:waste_report]
- activity returns the recent feed and per-person counts of added, used and discarded. [shopping.py:activity]
- barcode returns a BarcodeLookup from the cache or from the injected ProductLookup callable. [shopping.py:barcode] [shopping.py:ProductLookup]
- Module constants: BARCODE_FRESH (30 days), FEED_DAYS (7), FEED_MAX (200), MEMBER_DAYS (30). [shopping.py:BARCODE_FRESH] [shopping.py:FEED_DAYS] [shopping.py:FEED_MAX] [shopping.py:MEMBER_DAYS]

## Invariants
- Every read or change of one entry checks it belongs to the household first; otherwise NotFound. The repository update and delete calls take only the entry id, so this check is the guard. [use_cases.py:_owned_entry] [use_cases.py:update_entry] [use_cases.py:delete_entry]
- The same holds for shopping items: update and delete look the item up in the household first and raise NotFound. [shopping.py:_item] [shopping.py:update_item] [shopping.py:delete_item]
- Creating an entry, or moving it to another section, requires a section owned by the household; otherwise NotFound. [use_cases.py:_check_section] [use_cases.py:create_entry] [use_cases.py:update_entry]
- A new entry needs a food_item_id or a custom_name (InvalidInput), and a given food_item_id must exist (NotFound). [use_cases.py:create_entry]
- The unit falls back to the catalogue default. A food outside the catalogue with no unit is rejected with InvalidInput. [use_cases.py:create_entry]
- Purchase date defaults to today. A missing expiry date becomes purchase date plus the catalogue default shelf life when there is one; otherwise it stays empty. [use_cases.py:create_entry]
- An entry created with a freshness state gets a check time and a history event. The source is scan when source_assessment_id is set, else user. [use_cases.py:create_entry]
- On update, a history event and new check time are written only when a state is sent and it differs from the old one, or rechecked is true. The source is recheck or user. [use_cases.py:update_entry]
- A re-check without a freshness_state raises InvalidInput. So does an edit of an entry that is no longer active, and removing custom_name from an entry without a catalogue food. [use_cases.py:update_entry]
- take_outcome must read the entry with lock=True, so concurrent takes queue instead of both reading the old quantity. [use_cases.py:take_outcome]
- Only an active entry can be taken from; otherwise InvalidInput. The amount must be above 0 and at most what is left, enforced by rules.take. [use_cases.py:take_outcome]
- The entry stays active while some is left. At exactly zero its status becomes the outcome kind, consumed or discarded. [use_cases.py:take_outcome]
- The caller commits after take_outcome, and after create_entry with commit=False. [use_cases.py:take_outcome] [use_cases.py:create_entry]
- Paging of list_entries is cut in Python after sorting by urgency, so do not move limit and offset into the query alone. [use_cases.py:list_entries]
- The summary always returns 30 days ending today, with zeros for days without records; the 7-day list is its tail. [use_cases.py:summary]
- Adding a shopping food already open under the same name with a convertible unit sums into that row, keeps its unit, and adds the user to added_by once. [shopping.py:add_item]
- A shopping name is stripped and must not be empty (InvalidInput). When no open row merges, a given food_item_id must exist (NotFound). [shopping.py:add_item]
- A shopping item's category comes from the catalogue food, else the given category, else the category known for that name, else Other. [shopping.py:add_item]
- Changing is_done also sets done_at to now, or clears it. An empty change dict writes nothing. [shopping.py:update_item]
- Names for clear_bought are stripped, lower-cased and blanks dropped before the repository call. [shopping.py:clear_bought]
- suggestions reads the list with the default limit of 100, so only the first 100 items are used to exclude foods already on it. [shopping.py:suggestions]
- The activity feed covers 7 days and at most 200 lines. Person counts cover 30 days and skip cart lines and rows without a user. [shopping.py:activity]
- The feed cap relies on the repository returning rows newest first; activity does not sort. [shopping.py:activity]
- A barcode result is cached whether the product was found or not, and reused for 30 days before another lookup. [shopping.py:barcode] [shopping.py:BARCODE_FRESH]

## Side Effects
- Adds, updates and deletes stock entries through EntryRepository, then commits. [use_cases.py:create_entry] [use_cases.py:update_entry] [use_cases.py:delete_entry]
- Writes freshness history events through EntryRepository.add_event. [use_cases.py:create_entry] [use_cases.py:update_entry]
- Writes a used or discarded record, updates the entry quantity and status, and asks for a row lock. [use_cases.py:take_outcome]
- record_outcome commits the transaction. [use_cases.py:record_outcome]
- Adds, updates and deletes shopping items through ShoppingRepository, then commits. [shopping.py:add_item] [shopping.py:update_item] [shopping.py:delete_item] [shopping.py:clear_bought]
- On a cache miss, awaits the injected product lookup, saves the result in BarcodeCache and commits. [shopping.py:barcode]
- Reads the system clock for the default purchase date and freshness check times; the other functions take now or today as an argument. [use_cases.py:create_entry] [use_cases.py:update_entry]
- update_entry and update_item add keys to the caller's changes dict in place. [use_cases.py:update_entry] [shopping.py:update_item]

## Verification
- Run: `cd backend && uv run pytest tests/test_api_flow.py tests/test_inventory_concurrency.py tests/test_shopping.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
