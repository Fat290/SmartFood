# Smart Food Guardian Blueprint

## System Overview

A web app that keeps track of the food in a household's kitchen. A user photographs food; the app names it, suggests a freshness state for the few fruits and vegetables its classifier was trained on, and stores what the user confirms. On top of that stock it offers storage advice, reminders, a shared shopping list, a week menu, dish ideas, a meal log and a kitchen assistant.

- **frontend**: a Next.js app (installable PWA with a 3D kitchen). It calls the backend over HTTP with a session cookie and listens to its live-event streams.
- **backend**: one FastAPI process serving `/api/v1`, with five contexts: advisory, identity, inventory, notification and recognition.
- **PostgreSQL** with the `vector` and `pg_trgm` extensions holds all data. Photos go to Cloudinary or, without it, to local files.
- In production, Caddy is the only container that publishes ports and passes requests to the two apps `[Caddyfile:reverse_proxy]` `[docker-compose.prod.yml:caddy]`.

Model training (`ml/`) is local only and not in git. The backend reads the exported ONNX files from the folder named by `ONNX_MODELS_DIR` `[docker-compose.prod.yml:ONNX_MODELS_DIR]`.

## Local Interface & Invariants

The root holds no program code, only run and deploy configuration:

- `docker-compose.yml` starts the development database `[docker-compose.yml:postgres]`.
- `docker-compose.prod.yml` describes the four production containers: caddy, postgres, backend and frontend `[docker-compose.prod.yml:services]`.
- `.github/workflows/ci.yml` checks every push. A push to `main` that passes also builds both images, applies the database migrations and restarts the live site `[.github/workflows/ci.yml:alembic upgrade head]`.

## Subdirectories & System Boundaries

- backend: [./backend/EGM.md](./backend/EGM.md) - the API, the stock and advice rules, the scan pipeline, reminders, database migrations and data-loading scripts.
- frontend: [./frontend/EGM.md](./frontend/EGM.md) - the screens, the 3D kitchen, client state, the generated API client and the service worker.
- deploy: [./deploy/EGM.md](./deploy/EGM.md) - one-time preparation of the production server.

## Global Invariants

- **Advice is fixed text chosen by the freshness state, never written by a model.** The frontend only translates it `[backend/app/modules/inventory/domain/rules.py:ADVICE]` `[frontend/src/lib/i18n.tsx:useLabels]`.
- **Use-soon and spoiled food never gets a day count**, on either side `[backend/app/modules/inventory/domain/rules.py:days_left]` `[frontend/src/store/useFoodStore.ts:showsDays]`.
- **Nothing from a scan is stored until the user confirms it**, and spoiled items are refused `[backend/app/modules/recognition/application/use_cases.py:confirm_scan]` `[frontend/src/components/ui/AIScanner.tsx:blocked]`.
- **Frontend types come from the backend's OpenAPI schema.** After an API change run `pnpm gen:api`; never edit the generated client `[frontend/openapi-ts.config.ts:defineConfig]`.
- **The backend must run as one process.** Rate limits, quotas, live events and the reminder job live in its memory `[backend/app/core/rate_limit.py:Limit]` `[backend/app/core/events.py:_subscribers]`.
- **Only Caddy may publish ports**, because ports published by Docker bypass the server's firewall `[docker-compose.prod.yml:caddy]`.

## Global Side Effects

- Reads and writes PostgreSQL `[backend/app/core/db.py:engine]`.
- Sends photos and kitchen text to Google Gemini `[backend/app/core/gemini.py:ask_json]`.
- Stores photos in Cloudinary or in local files `[backend/app/modules/recognition/infrastructure/storage.py:get_storage]`.
- Looks up barcodes in Open Food Facts `[backend/app/modules/inventory/infrastructure/openfoodfacts.py:lookup]`.
- Checks Google sign-in tokens `[backend/app/modules/identity/infrastructure/google.py:verify_token]`.
- Sends push messages through browser push services `[backend/app/modules/notification/infrastructure/push.py:WebPushSender]`.

## System Verification

- Backend, with the development database running: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- Frontend: `cd frontend && pnpm tsc --noEmit && pnpm lint && pnpm test:cov`
