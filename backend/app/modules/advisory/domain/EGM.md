# Advisory / Domain

## Overview
Pure Python rules of the Advisory context: no database, network or LLM calls. Model output and kitchen stock come in as dataclasses, and code here decides what may be shown, planned or reminded. assistant.py and rag.py guard the chat. cook.py, plan.py and recipes.py handle dishes, the week menu and catalogue ranking. shelf_life.py does the FoodKeeper lookup, notifications.py the reminder texts, meals.py the nutrient arithmetic and shopping_ideas.py the AI idea filter. `__init__.py` is empty.

Depends on: app.modules.inventory.domain.shopping: unit conversion through converted().

## Interface
- SourceKind is one of foodkeeper, nutrition, kitchen, shopping, recipes. Cited is one numbered source (kind, ref, title, content). Reply holds the checked text, its cited sources and the number of removed sentences. [assistant.py:SourceKind] [assistant.py:Cited] [assistant.py:Reply]
- check_reply(text, sources) makes the final reply: drops uncited figures, drops invalid citations and renumbers the rest. [assistant.py:check_reply]
- visible_so_far(text, sources) returns the part of a streaming reply that may already be shown. [assistant.py:visible_so_far]
- plain_history(text) strips [n] markers from an earlier reply before the model sees it again. [assistant.py:plain_history]
- NEEDS maps a figure type to the source kinds allowed to back it. NO_FIGURES is the fixed note in Vietnamese and English. [assistant.py:NEEDS] [assistant.py:NO_FIGURES]
- Embedder is the embedding port with one async method, embed_query(text). Source is a vector search hit (chunk_id, title, content, similarity). [rag.py:Embedder] [rag.py:Source]
- kitchen_line() describes one food for the assistant's kitchen source. MIN_SIMILARITY is the cosine cut-off for FoodKeeper hits. [rag.py:kitchen_line] [rag.py:MIN_SIMILARITY]
- Dish, CookIngredient, Checked and Kitchen are the cook data types. Kitchen holds the stock plus quantity and unit per entry. [cook.py:Dish] [cook.py:CookIngredient] [cook.py:Checked] [cook.py:Kitchen]
- clean(raw, shown, allergies, avoid, limit, from_kitchen) filters and normalises AI dishes. harmful() tests one dish against allergies. [cook.py:clean] [cook.py:harmful]
- check(dish, kitchen, offset, left) matches each ingredient to a kitchen entry and computes how much the dish takes. [cook.py:check]
- usable(stock) lists food the model may see. stock_key(stock) is a hash used to tell that the kitchen changed. [cook.py:usable] [cook.py:stock_key]
- Cook constants: STYLES, MAX_DISHES, MAX_STEPS, MAX_INGREDIENTS. [cook.py:STYLES] [cook.py:MAX_DISHES] [cook.py:MAX_STEPS] [cook.py:MAX_INGREDIENTS]
- Meal is one planned meal (id, day, slot, dish, cooked). Slot is (date, slot name). SLOTS is breakfast, lunch, dinner, and order() is the sort key. [plan.py:Meal] [plan.py:Slot] [plan.py:SLOTS] [plan.py:order]
- lay() assigns kitchen food to coming meals and returns what is left. late() checks yesterday's uncooked meals. meal_by_food() maps each entry to its first coming meal. [plan.py:lay] [plan.py:late] [plan.py:meal_by_food]
- menu_lines() renders the menu for the assistant prompt. unplanned() lists urgent food that no meal uses. empty_slots() lists free meals from now on. [plan.py:menu_lines] [plan.py:unplanned] [plan.py:empty_slots]
- fill() picks a dish for each free meal. scaled() rescales a dish to another number of servings. [plan.py:fill] [plan.py:scaled]
- Recipe, Ingredient, Stock, Use and Suggestion are the catalogue ranking types. Stock is also used by cook.py and plan.py. [recipes.py:Recipe] [recipes.py:Ingredient] [recipes.py:Stock] [recipes.py:Use] [recipes.py:Suggestion]
- suggest() ranks recipes for now (default limit 5). plan_week() returns one suggestion or None per day (default 7 days) plus use-soon food left out. scale() scales one quantity. [recipes.py:suggest] [recipes.py:plan_week] [recipes.py:scale]
- FoodKeeperRecord, StorageWindow, Prediction and ZoneAdvice are the shelf-life types. Zone, Freshness and Method are literals. [shelf_life.py:FoodKeeperRecord] [shelf_life.py:StorageWindow] [shelf_life.py:Prediction] [shelf_life.py:ZoneAdvice] [shelf_life.py:Zone] [shelf_life.py:Freshness] [shelf_life.py:Method]
- predict() gives remaining days and the use-by date for one zone. zone_advice() does it for every documented zone, current zone first. suggest_zone() picks where to store a new food. [shelf_life.py:predict] [shelf_life.py:zone_advice] [shelf_life.py:suggest_zone]
- match_record(name, records) finds the FoodKeeper record of an English or Vietnamese name. describe() makes the text chunk of a record. to_days() converts FoodKeeper metrics to days. [shelf_life.py:match_record] [shelf_life.py:describe] [shelf_life.py:to_days]
- due() returns the reminder a food deserves, or None. Due carries type, English message, Vietnamese text, name, kind and planned flag. NotificationType and Kind are literals. [notifications.py:due] [notifications.py:Due] [notifications.py:NotificationType] [notifications.py:Kind]
- with_meal() adds the planned meal to a reminder. just_reached() tells if today is the day a food came within reach. digest() merges reminders into one push text per language. [notifications.py:with_meal] [notifications.py:just_reached] [notifications.py:digest]
- portion() and total() compute nutrients, streak() counts logged days in a row, same_food() checks a USDA match. SHOWN, MAX_GRAMS, MealType and Nutrients are shared definitions. [meals.py:portion] [meals.py:total] [meals.py:streak] [meals.py:same_food] [meals.py:SHOWN] [meals.py:MAX_GRAMS] [meals.py:MealType] [meals.py:Nutrients]
- Idea is one shopping idea. clean() filters AI ideas. context_text() builds the labelled kitchen lines for the model. UNITS, ZONES and CATEGORIES are the allowed values. [shopping_ideas.py:Idea] [shopping_ideas.py:clean] [shopping_ideas.py:context_text] [shopping_ideas.py:UNITS] [shopping_ideas.py:ZONES] [shopping_ideas.py:CATEGORIES]

## Invariants
- A sentence with a duration must cite a foodkeeper or kitchen source. A sentence with a nutrient amount must cite a nutrition source. Otherwise the sentence is removed. [assistant.py:NEEDS] [assistant.py:_keeps]
- Figures written as words in Vietnamese or English count as figures. A frequency such as "once a day" does not, and "100 g" is ignored as the reference serving. [assistant.py:_NUMBER] [assistant.py:_WORDS] [assistant.py:_PER_100_G]
- A list item without its own citation inherits the citations of the last non-list line. If every item of a list is dropped, the sentence announcing it goes too. [assistant.py:check_reply]
- Several sources in one bracket (`[26, 28]`) are split into `[26][28]` before the check, in the stream and in the stored reply. [assistant.py:_split_citations]
- If sentences were removed and no figure is left, the app appends a fixed note, in Vietnamese when the text has Vietnamese letters, else in English: NO_STORAGE_TIME when only storage times were dropped, NO_FIGURES otherwise. [assistant.py:check_reply] [assistant.py:NO_FIGURES] [assistant.py:NO_STORAGE_TIME]
- A reply is the model's own reasoning when it starts with meta talk ("User asks", "Let's see", "the prompt says") or, to a question with Vietnamese letters that does not ask for English, its first 8 or more words are plain ASCII. [assistant.py:is_thinking] [assistant.py:THINKING_WORDS]
- Citations to numbers never given are deleted. The rest are renumbered 1..n, and only cited sources are returned. [assistant.py:check_reply]
- A streaming reply shows only finished sentences and lines, each passed by the same figure check, so an uncited figure never reaches the screen. [assistant.py:visible_so_far]
- FoodKeeper hits below cosine similarity 0.55 do not count as a match. [rag.py:MIN_SIMILARITY]
- Semi-Fresh and Rotten food never gets a date, day count, window or tip. predict() returns None for both values, zone_advice() returns an empty list, kitchen_line() gives only the fixed advice. [shelf_life.py:predict] [shelf_life.py:zone_advice] [rag.py:kitchen_line]
- The use-by date is the purchase date plus the shortest time in the FoodKeeper window. The catalogue default is used only when the record has no window for the zone. [shelf_life.py:predict]
- When FoodKeeper states a rule without a figure for the zone, no date is given and the catalogue default is not used. [shelf_life.py:predict]
- In zone_advice() the catalogue default counts only for the food's current zone. Other zones appear only if FoodKeeper has a window or a tip for them. [shelf_life.py:zone_advice]
- suggest_zone() picks the latest date outside the freezer, the freezer only when no other zone has a date, and Fridge when nothing has a date. [shelf_life.py:suggest_zone]
- A month counts as 30 days and a year as 365. An unknown metric gives None. [shelf_life.py:METRIC_DAYS] [shelf_life.py:to_days]
- Name matching tries VI_NAMES, then ALIASES, then record name, then keywords. A numeric target is a fixed record id with no fallback. Ties prefer a fridge window, then no subtitle, then the lowest id. [shelf_life.py:match_record] [shelf_life.py:VI_NAMES] [shelf_life.py:ALIASES]
- Unaccented Vietnamese names work only when the spelling has a single target. Matching on leading words needs the exact diacritics. [shelf_life.py:VI_PLAIN] [shelf_life.py:_vi_target]
- Raw fish and meat names are aliased to raw, shorter-keeping records so they never match smoked or canned ones. Keep this when adding names. [shelf_life.py:ALIASES]
- Rotten food is never shown to the model, never counts as at home and is never planned. [cook.py:usable] [cook.py:check] [recipes.py:_usable] [plan.py:unplanned]
- An AI ingredient pointing at an entry that was not shown, or is Rotten, loses its entry_id and becomes one to buy. [cook.py:clean]
- AI dish caps: 6 dishes by default, 15 ingredients, 12 steps, name 120 characters, label 80, summary 200, step 400, minutes 5-240, servings 1-12, grams 0-2000 per ingredient. [cook.py:clean] [cook.py:MAX_DISHES] [cook.py:MAX_INGREDIENTS] [cook.py:MAX_STEPS]
- A dish is dropped if it has no name, repeats a name or an avoided one, has no ingredients, matches an allergy, or (with from_kitchen) uses nothing from the kitchen. [cook.py:clean] [cook.py:harmful]
- A dish summary that mentions nutrition or weight loss is blanked. Unknown styles become "other" and unknown units become None. [cook.py:_NUTRITION] [cook.py:clean]
- Allergy matching is a case-insensitive substring test in both directions (allergy in name, or name in allergy). [shopping_ideas.py:_allergic]
- check() takes the dish's own entry if it is still usable, else a usable entry with the same name (never for staples), else nothing. [cook.py:check]
- For a dish planned on a later day, Semi-Fresh food and food past its date by then do not count. For today (offset 0) the date is not checked. [cook.py:check]
- check() changes the `left` dict it is given, so callers who only want a trial must pass a copy. The amount taken never exceeds what is there, and units that do not convert take None. [cook.py:check] [plan.py:fill]
- stock_key() changes when entries are added, removed or change freshness, not when part of an entry is used. [cook.py:stock_key]
- Meals are laid in day and slot order, each taking from what earlier ones leave. Cooked and past meals take nothing. Yesterday's uncooked meals are checked but reserve nothing. [plan.py:lay] [plan.py:late]
- empty_slots() never offers past days, today's breakfast from 10:00 or today's lunch from 14:00. [plan.py:empty_slots] [plan.py:_OVER]
- fill() places no name twice or already taken. Breakfast needs a breakfast dish or one of at most 15 minutes, and breakfast dishes never go to lunch or dinner. [plan.py:fill] [plan.py:BREAKFAST_MINUTES]
- With strict, fill() places a dish only when at least half of its non-staple ingredients are at home. It ranks by food on its last day, use-soon food, share at home, saved, then input order. [plan.py:fill] [plan.py:MIN_AT_HOME]
- Use soon means Semi-Fresh or 0 to 3 days left. Food past its date is not use soon. [recipes.py:_use_soon] [recipes.py:USE_SOON_DAYS]
- A catalogue recipe needs at least 50% of its ingredients at home. Each use-soon ingredient adds 30 points when expiring food is prioritised. [recipes.py:MIN_MATCH] [recipes.py:URGENT_WEIGHT] [recipes.py:_match]
- In plan_week() each entry feeds one meal and each recipe appears once. Semi-Fresh food is only for today and dated food only up to its date. Quantities are not compared (marked shortcut). [recipes.py:plan_week] [recipes.py:_plannable]
- Reminder order is fixed: Rotten, then Semi-Fresh not checked for 2 or more days, then Semi-Fresh, then past date, then within remind_days (default 2). Texts are hard-coded, never generated. [notifications.py:due] [notifications.py:RECHECK_DAYS] [notifications.py:REMIND_DAYS]
- Only use_soon and expiring reminders get a planned meal added. Spoiled and past-date ones stay unchanged. [notifications.py:with_meal]
- just_reached() is true only when days_left is 0 or exactly remind_days, and never for Semi-Fresh or Rotten food. [notifications.py:just_reached]
- digest() uses a single reminder's own text. Several are grouped as spoiled, use soon, past, expiring, with at most 3 names per group plus a "+n" count. [notifications.py:digest] [notifications.py:_NAMES]
- Nutrients are the USDA value per 100 g times grams, rounded to 1 decimal. A nutrient USDA does not list stays out and is never guessed. [meals.py:portion] [meals.py:total]
- MAX_GRAMS sets the limit of one ingredient of one meal at 3000 g. It is only defined here, and the request schemas import it. [meals.py:MAX_GRAMS]
- A USDA row is the same food only if it contains every query word longer than 2 letters that is not a state or preparation word. [meals.py:same_food] [meals.py:STATE_WORDS]
- The logging streak is not broken when today has no meal yet. [meals.py:streak]
- At most 6 shopping ideas. Ideas with no name, already on the list, repeated or allergenic are dropped. A reason with any digit is blanked. [shopping_ideas.py:clean] [shopping_ideas.py:MAX_IDEAS]
- Idea quantity is kept in 0.1-9999, or 1 when not positive. Name is cut at 120 characters and reason at 160. Unknown unit, zone and category become pcs, Fridge and Other. [shopping_ideas.py:clean] [shopping_ideas.py:MAX_QUANTITY]
- The model's kitchen context lists at most 40 items per line and writes "none" for an empty list. [shopping_ideas.py:context_text]

## Side Effects
- None

## Verification
- Run: `cd backend && uv run pytest tests/test_advisory_rules.py tests/test_assistant_rules.py tests/test_cook.py tests/test_plan.py tests/test_meals.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
