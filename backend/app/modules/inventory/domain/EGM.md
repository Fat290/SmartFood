# Inventory / Domain

## Overview
The inventory domain in plain Python, with no database or framework imports. entities.py holds the value types and frozen dataclasses, and repositories.py holds the Protocol ports that other layers implement. rules.py has the freshness, urgency and quantity rules, reports.py the waste report, suggestions and barcode helpers, and shopping.py the unit conversion and merging for the shared list.

Depends on: app.core.exceptions (InvalidInput).

## Interface
- Literal types for stock: Zone (Fridge, Freezer, Pantry), EntryStatus (active, consumed, discarded), Freshness (Fresh, Semi-Fresh, Rotten), Outcome (consumed, discarded), EventSource (scan, user, recheck). [entities.py:Zone] [entities.py:EntryStatus] [entities.py:Freshness] [entities.py:Outcome] [entities.py:EventSource]
- Unit lists the eight stored units: pcs, g, kg, ml, l, pack, bunch, bulb. [entities.py:Unit]
- ShoppingSource is manual, used_up, discarded or recipe. ActivityKind is added, used, discarded or cart. [entities.py:ShoppingSource] [entities.py:ActivityKind]
- Storage and catalogue dataclasses: Location with its Sections, Category, CatalogItem. [entities.py:Location] [entities.py:Section] [entities.py:Category] [entities.py:CatalogItem]
- Entry is one stock item with its place, quantity, dates, status, freshness state and who added it. FreshnessEvent is one line of its history (state, used or discarded). [entities.py:Entry] [entities.py:FreshnessEvent]
- Summary and DayOutcome carry the dashboard counts. [entities.py:Summary] [entities.py:DayOutcome]
- ShoppingItem is one row of the shared list. Finished is a recently finished food that can be suggested. [entities.py:ShoppingItem] [entities.py:Finished]
- Waste report types: OutcomeRow (input record), WasteReport, CategoryOutcome, WastedFood, WeekOutcome, MemberOutcome. [entities.py:OutcomeRow] [entities.py:WasteReport] [entities.py:CategoryOutcome] [entities.py:WastedFood] [entities.py:WeekOutcome] [entities.py:MemberOutcome]
- Activity and MemberActivity describe the kitchen feed and per-person counts. BarcodeLookup is a product lookup result, found or not. [entities.py:Activity] [entities.py:MemberActivity] [entities.py:BarcodeLookup]
- StorageRepository port: list_tree, create_default, owns_section, move_stock. [repositories.py:StorageRepository]
- CatalogRepository port: categories, items, get_item. [repositories.py:CatalogRepository]
- EntryRepository port: list, get (with optional lock), add, update, delete, add_outcome, add_event, history, outcome_counts, commit. [repositories.py:EntryRepository]
- ShoppingRepository port: list, get, find_open, category_of, names, clear_bought, add, update, delete, commit. [repositories.py:ShoppingRepository]
- RecordRepository port: outcome_rows, finished_since, activity. [repositories.py:RecordRepository]
- BarcodeCache port: get, save, commit. [repositories.py:BarcodeCache]
- DEFAULT_STORAGE defines the starting kitchen: a Refrigerator with Freezer, Upper Shelf, Crisper Drawer and Door Shelf, and a Pantry with a Dry Rack. [rules.py:DEFAULT_STORAGE]
- urgency_key, zone_of, freshness_score, days_left, advice and is_expiring_soon compute an entry's order, zone, score, countdown and advice. [rules.py:urgency_key] [rules.py:zone_of] [rules.py:freshness_score] [rules.py:days_left] [rules.py:advice] [rules.py:is_expiring_soon]
- take returns what is left after using an amount. ADVICE and EXPIRING_SOON_DAYS are the shared constants. [rules.py:take] [rules.py:ADVICE] [rules.py:EXPIRING_SOON_DAYS]
- month_range, waste_report and suggestions build the monthly report and the shopping suggestions. Constants: TOP_WASTED (5), SUGGEST_DAYS (14). [reports.py:month_range] [reports.py:waste_report] [reports.py:suggestions] [reports.py:TOP_WASTED] [reports.py:SUGGEST_DAYS]
- valid_gtin checks a barcode. category_from_tags maps Open Food Facts tags to an app category. [reports.py:valid_gtin] [reports.py:category_from_tags]
- converted expresses an amount in another unit. merged gives an open shopping item's new amount. [shopping.py:converted] [shopping.py:merged]

## Invariants
- Safety rule: advice text is a fixed table keyed by state and is never generated. Its comment says it matches the frontend table. [rules.py:ADVICE] [rules.py:advice]
- Safety rule: Semi-Fresh and Rotten entries never get a day count. Only Fresh or unassessed entries with an expiry date do. [rules.py:days_left]
- Expiring soon means 0 to 3 days left inclusive. Past dates and Semi-Fresh or Rotten entries do not count. [rules.py:is_expiring_soon] [rules.py:EXPIRING_SOON_DAYS]
- Urgency order is Rotten, Semi-Fresh, then Fresh and unassessed together. Ties go by nearest expiry date (no date last), then lower-case name. [rules.py:urgency_key] [rules.py:_RANK]
- The freshness score is the rounded mean of Fresh 100, Semi-Fresh 50, Rotten 0 over assessed entries only. It is None when nothing is assessed. [rules.py:freshness_score] [rules.py:_SCORE]
- Zone: storage type pantry is always Pantry. Storage type freezer, or a temperature at or below 0 C, is Freezer. Everything else is Fridge. [rules.py:zone_of]
- A taken amount must be above 0 and not more than the quantity; otherwise InvalidInput. The result is never negative. [rules.py:take]
- A month range includes its start and excludes its end. The input must be in year-month form; the function has no error handling of its own. [reports.py:month_range]
- The waste report counts records, not quantities. The waste rate is discarded over all records, rounded to 3 decimals, or None with no records. [reports.py:waste_report]
- Report order: categories by most discarded, then most used, then name; top 5 discarded foods by count, then name; members by name, with no ranking. [reports.py:waste_report] [reports.py:TOP_WASTED]
- Report weeks run Monday to Sunday, starting from the Monday on or before the month start. A missing category becomes Other and a missing person becomes a question mark. [reports.py:waste_report]
- Suggestions keep only the latest finish per lower-case name, newest first, and drop names in stock or on the list. Both name sets must already be lower case. [reports.py:suggestions]
- A valid barcode has 8, 12, 13 or 14 digits and a correct GS1 check digit. [reports.py:valid_gtin]
- Barcode categories match by substring in a fixed order, and the first match wins. No match gives Other. [reports.py:category_from_tags] [reports.py:_OFF_CATEGORIES]
- Only kg with g, and l with ml, convert (factor 1000). Any other pair of different units does not convert and returns None. [shopping.py:_BASE] [shopping.py:converted]
- When merging, the total is in the open item's unit. A missing open unit counts as pcs, a missing new unit takes the open item's, and a missing or zero amount counts as 1. [shopping.py:merged]
- merged returns None when units do not convert, so the two amounts stay separate rows. [shopping.py:merged]
- Port contracts: history is oldest first, activity is newest first, and the shopping list has open items before bought ones. [repositories.py:EntryRepository] [repositories.py:RecordRepository] [repositories.py:ShoppingRepository]
- Port contracts: find_open ignores case, clear_bought expects lower-case names, and finished_since returns only entries that are no longer active. [repositories.py:ShoppingRepository] [repositories.py:RecordRepository]
- Update and delete on the entry and shopping ports take no household id, so callers must check ownership first. [repositories.py:EntryRepository] [repositories.py:ShoppingRepository]
- All entity dataclasses are frozen. Changes go through repository value dicts, not by editing an entity. [entities.py:Entry] [entities.py:ShoppingItem] [repositories.py:EntryRepository]

## Side Effects
- None

## Verification
- Run: `cd backend && uv run pytest tests/test_inventory_rules.py tests/test_shopping.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
