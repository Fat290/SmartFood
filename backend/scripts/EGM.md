# Scripts

## Overview
Command-line tools, run by hand from backend/. export_openapi writes the API schema for the frontend and gen_vapid prints Web Push keys. ingest_fooddata and ingest_foodkeeper load the USDA data. seed_data fills an empty dev database, and seed_demo then rebuilds the full demo kitchen.

Depends on: app.main (the FastAPI app); app.core (db, models, security); app.modules.advisory (use cases, domain rules, repository, models, ai, fooddata, foodkeeper); app.modules.inventory (rules, models, repositories); PostgreSQL with pgvector; USDA FoodData Central download site; Google Gemini API; httpx; py_vapid and cryptography.

## Interface
- `uv run python -m scripts.export_openapi` writes frontend/openapi.json, the input of `pnpm gen:api`. It overwrites that file and touches no database rows. [export_openapi.py:main] [export_openapi.py:TARGET]
- `uv run python -m scripts.gen_vapid` prints a new VAPID_PUBLIC_KEY and VAPID_PRIVATE_KEY line to paste into .env. It deletes and overwrites nothing. [gen_vapid.py:main]
- `uv run python -m scripts.ingest_fooddata` loads USDA FoodData Central into nutrition_foods. It deletes every row of that table first, then inserts the new ones. [ingest_fooddata.py:main] [ingest_fooddata.py:NutritionFood]
- `uv run python -m scripts.ingest_foodkeeper` embeds the FoodKeeper records for storage questions. It replaces only the food_knowledge_chunks rows whose source_ref starts with foodkeeper:. [ingest_foodkeeper.py:main]
- `uv run python -m scripts.seed_data` adds categories, foods, recipes and the demo user with a kitchen and stock, then prints row counts of all public tables. [seed_data.py:main] [seed_data.py:seed] [seed_data.py:report]
- seed_data overwrites the fields of its 9 recipes (matched by name) and deletes and re-adds their ingredient rows on every run. Other existing rows are left alone. [seed_data.py:RECIPES] [seed_data.py:seed]
- `uv run python -m scripts.seed_demo` rebuilds the demo kitchens. Run seed_data first. Add --no-ai to skip the cook and shopping idea calls to Gemini. [seed_demo.py:main] [seed_demo.py:through_api]
- seed_demo deletes stock entries, shopping items and planned meals of the two demo households, and meal logs, cook ideas, shopping ideas and notifications of the five demo users. [seed_demo.py:wipe]
- Deleting the stock entries in seed_demo also removes their usage and waste records, freshness events, predictions and reminders by database cascade. Scans and assistant chats are not deleted. [seed_demo.py:wipe]
- seed_demo overwrites the demo kitchen's name and invite code, each demo account's household and role, and the demo user's kitchen profile. [seed_demo.py:accounts] [seed_demo.py:PROFILE] [seed_demo.py:through_api]
- DEMO_EMAIL and DEMO_PASSWORD are the shared dev login. seed_demo imports them, and all five demo accounts use the same password. [seed_data.py:DEMO_EMAIL] [seed_data.py:DEMO_PASSWORD] [seed_demo.py:PEOPLE] [seed_demo.py:ALONE]

## Invariants
- seed_data and seed_demo are meant for development only, but neither script checks settings.env. Nothing stops a run against a production DATABASE_URL. [seed_data.py:seed] [seed_demo.py:main]
- seed_data runs in one transaction. If the demo user already exists, it skips the household, storage and stock part and still commits the catalogue and recipes. [seed_data.py:seed]
- seed_demo stops with nothing changed when the demo user is missing, or when a non-demo account lives in either demo kitchen. [seed_demo.py:accounts]
- In seed_demo the account setup, wipe and stock rebuild share one transaction. Reminders and API calls come after that commit, so a later failure leaves a partly filled demo. [seed_demo.py:main]
- Demo entries get a freshness state only for the seven foods the classifier supports. All other foods stay unchecked. [seed_demo.py:CHECKS]
- The 40-day history uses a fixed random seed, so its random choices repeat on every run. Generated times are never in the future. [seed_demo.py:stock] [seed_demo.py:at]
- seed_demo raises reminders with the push argument set to None, so no Web Push goes to real devices. [seed_demo.py:main]
- AI ideas are optional in seed_demo: a failed AI call is printed and skipped. Any other API error stops the script. [seed_demo.py:through_api]
- seed_demo ends with asserts on stock count, waste counts, activity kinds, member count, shopping suggestions and daily calories (above 800 for each of 14 days). [seed_demo.py:through_api] [seed_demo.py:MEAL_DAYS]
- seed_demo's meals refer to fixed USDA ids, which are rows that ingest_fooddata loads. [seed_demo.py:USDA]
- ingest_fooddata deletes and reloads in one transaction, in batches of 1000. A failure keeps the old rows. Zip files that already exist are not downloaded again. [ingest_fooddata.py:main] [ingest_fooddata.py:BATCH] [ingest_fooddata.py:download]
- ingest_foodkeeper needs a Gemini key and the local FoodKeeper JSON file, else it exits. Old chunks are replaced only after every embedding has succeeded. [ingest_foodkeeper.py:main]
- Embedding runs in batches of 90 with a 62 s pause between them. A 429 is retried, at most 4 tries per batch. [ingest_foodkeeper.py:BATCH] [ingest_foodkeeper.py:PAUSE_SECONDS] [ingest_foodkeeper.py:embed_with_retry]

## Side Effects
- Overwrites the file frontend/openapi.json. Importing the app for it also reads settings and creates the media folder. [export_openapi.py:main] [export_openapi.py:app]
- Prints a private key to the terminal. [gen_vapid.py:main]
- Downloads the USDA zip files into backend/data/fooddata and writes nutrition_foods. [ingest_fooddata.py:download] [ingest_fooddata.py:main]
- Calls the Gemini embedding API, reads food_items, writes food_knowledge_chunks and commits. Prints which food maps to which record. [ingest_foodkeeper.py:main]
- seed_data writes food categories, food items, recipes, recipe ingredients, households, users, storage locations, storage sections and inventory entries. [seed_data.py:seed]
- seed_demo writes households, users, default storage, stock entries, freshness events, usage and waste records, shopping items and notifications directly. [seed_demo.py:accounts] [seed_demo.py:stock]
- seed_demo also calls the app's own API in process (no server needed) to write the profile, meals, predictions, week menu and AI ideas. It then backdates meal_logs rows. [seed_demo.py:through_api]
- seed_demo may call Gemini for cook and shopping ideas unless --no-ai is given. [seed_demo.py:through_api]
- seed_demo prints the demo account emails, invite codes and the shared demo password. [seed_demo.py:main]

## Verification
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- No test covers the scripts. Running `scripts.seed_demo` ends with its own asserts, but it rewrites the demo kitchens.
