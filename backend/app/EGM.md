# App (FastAPI entry point)

## Overview
main.py builds the FastAPI application. It sets up the middlewares, error handlers and all context routers under /api/v1, adds the health route, serves local photos at /media, and starts the reminder scheduler. The contexts live in app/modules and the shared setup in app/core.

Depends on: app.core (body_limit, config, deps, exceptions, rate_limit); app.modules.advisory (scheduler and routers); app.modules.identity (routers); app.modules.inventory (routers); app.modules.notification (router); app.modules.recognition (router); FastAPI and Starlette; PostgreSQL through SQLAlchemy.

## Interface
- app is the FastAPI instance (ASGI entry point app.main:app). Scripts also import it. [main.py:app]
- api is the router with the prefix /api/v1. It includes 18 context routers. [main.py:api]
- GET /api/v1/health: no sign-in needed, runs SELECT 1 and returns 200 with status ok. It fails when the database does not answer. [main.py:health]
- GET /media/{path} serves files from media_dir without sign-in. [main.py:StaticFiles]
- GET /docs, /redoc and /openapi.json exist only when env is not production. [main.py:app]
- operation_id names each operation tag_function. The generated TypeScript SDK names come from it. [main.py:operation_id]
- Identity routers: auth, users, households. [main.py:auth_router] [main.py:users_router] [main.py:households_router]
- Inventory routers: storage, catalog, inventory, reports, shopping, barcode. [main.py:storage_router] [main.py:catalog_router] [main.py:inventory_router] [main.py:reports_router] [main.py:shopping_router] [main.py:barcode_router]
- Advisory routers: ideas, advisory, recipes, assistant, meals, cook, plan. [main.py:ideas_router] [main.py:advisory_router] [main.py:recipes_router] [main.py:assistant_router] [main.py:meals_router] [main.py:cook_router] [main.py:plan_router]
- Recognition router (vision) and Notification router. [main.py:vision_router] [main.py:notifications_router]
- Subdirectory `core`: [./core/EGM.md](./core/EGM.md) - settings, database, sign-in dependencies, errors, limits, the Gemini client and the live-event feed
- Subdirectory `modules`: [./modules/EGM.md](./modules/EGM.md) - the five bounded contexts

## Invariants
- CORSMiddleware must be added last so that it is outermost. Otherwise 413 and 429 answers lack CORS headers and the browser reports a CORS error. [main.py:CORSMiddleware]
- Request order is CORS, then body limit, then rate limit. A request refused for a declared oversized body does not use up the rate limit. [main.py:BodyLimitMiddleware] [main.py:RateLimitMiddleware]
- Renaming a route function or its first tag changes the operation id, and so the generated frontend SDK name. [main.py:operation_id]
- The reminder scheduler does not start when env is test. It is shut down without waiting when the app stops. [main.py:lifespan]
- CORS allows credentials, all methods and all headers, but only for the origins or regex in settings. [main.py:CORSMiddleware]
- DomainError, PayloadTooLarge and RequestValidationError each have a registered handler, so errors keep one JSON shape. [main.py:domain_error_handler] [main.py:payload_too_large_handler] [main.py:validation_error_handler]
- /media is mounted in every environment, even when Cloudinary is configured. [main.py:StaticFiles]

## Side Effects
- Importing main.py creates the media_dir folder when it is missing. [main.py:Path]
- Starts the hourly reminder jobs in this process at startup. [main.py:lifespan] [main.py:scheduler]
- The health route runs one read query on the database. [main.py:health]

## Verification
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
