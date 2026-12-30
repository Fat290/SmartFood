# Core

## Overview
Shared setup used by every bounded context: settings, the async database engine, request dependencies, errors, password and token helpers. It also holds two ASGI middlewares (body size and per-IP rate limit), the shared Gemini client helpers, and an in-process live-event feed per household. models.py only imports every context's models so that Base.metadata is complete.

Depends on: app.modules.identity.infrastructure.models (User, in deps.py); infrastructure models of all five contexts (in models.py); PostgreSQL through SQLAlchemy asyncio and asyncpg; Google Gemini API (google-genai); FastAPI and Starlette; pydantic and pydantic-settings; PyJWT; pwdlib (argon2); Pillow.

## Interface
- BodyLimitMiddleware is a plain ASGI middleware that limits request body size. max_body(method, path) returns the limit in bytes for a request. [body_limit.py:BodyLimitMiddleware] [body_limit.py:max_body]
- settings is the single Settings instance, read from the environment or backend/.env. Unknown variables are ignored. [config.py:settings] [config.py:Settings]
- Required settings without a default: database_url and jwt_secret. Startup fails without them. [config.py:database_url] [config.py:jwt_secret]
- General and sign-in settings: env (development, test or production), timezone, jwt_expire_minutes, cors_origins, cors_origin_regex, auth_dev_fallback, demo_user_email, google_client_id. [config.py:env] [config.py:timezone] [config.py:jwt_expire_minutes] [config.py:cors_origins] [config.py:cors_origin_regex] [config.py:auth_dev_fallback] [config.py:demo_user_email] [config.py:google_client_id]
- Gemini and photo storage settings: gemini_api_key, gemini_model, gemini_timeout_seconds, gemini_embedding_model, cloudinary_url, media_dir, public_base_url, scan_max_bytes. [config.py:gemini_api_key] [config.py:gemini_model] [config.py:gemini_timeout_seconds] [config.py:gemini_embedding_model] [config.py:cloudinary_url] [config.py:media_dir] [config.py:public_base_url] [config.py:scan_max_bytes]
- Inference settings: inference_concurrency (2), inference_timeout_seconds (60), onnx_models_dir (the freshness classifiers). [config.py:inference_concurrency] [config.py:inference_timeout_seconds] [config.py:onnx_models_dir]
- Other service settings: open_food_facts_url, vapid_public_key, vapid_private_key, vapid_subject. [config.py:open_food_facts_url] [config.py:vapid_public_key] [config.py:vapid_private_key] [config.py:vapid_subject]
- engine is the async SQLAlchemy engine. SessionLocal is the async session factory. [db.py:engine] [db.py:SessionLocal]
- Base is the declarative base with fixed constraint names. UUIDPk is a mixin that adds a UUID id. created_at() is a timestamptz column with a now() default. one_of(column, values) builds the SQL for a CHECK constraint. [db.py:Base] [db.py:UUIDPk] [db.py:created_at] [db.py:one_of]
- SessionDep injects one database session per request, from get_session. [deps.py:SessionDep] [deps.py:get_session]
- CurrentUserId injects the caller's user id. CurrentHouseholdId injects the caller's household id. [deps.py:CurrentUserId] [deps.py:CurrentHouseholdId] [deps.py:get_current_user_id] [deps.py:get_current_household_id]
- PageLimit and PageOffset are the shared paging query types. SESSION_COOKIE holds the access token, REFRESH_COOKIE the refresh token. [deps.py:PageLimit] [deps.py:PageOffset] [deps.py:SESSION_COOKIE] [deps.py:REFRESH_COOKIE]
- publish(household_id, by, area, action, name, count) sends a live change to a kitchen. stream(household_id, allowed) yields server-sent event text and asks allowed() again every PING_SECONDS; it ends when the answer is no. Area is one of stock, shopping, household, plan. [events.py:publish] [events.py:stream] [events.py:Area]
- Domain errors and statuses: DomainError 400, NotFound 404, Conflict 409, InvalidInput 422, Unauthorized 401, Forbidden 403, TooManyRequests 429 (code rate_limited), Unavailable 503. [exceptions.py:DomainError] [exceptions.py:NotFound] [exceptions.py:Conflict] [exceptions.py:InvalidInput] [exceptions.py:Unauthorized] [exceptions.py:Forbidden] [exceptions.py:TooManyRequests] [exceptions.py:Unavailable]
- PayloadTooLarge is a 413 HTTPException, not a DomainError. [exceptions.py:PayloadTooLarge]
- Three exception handlers are registered by main.py: domain_error_handler, payload_too_large_handler, validation_error_handler. [exceptions.py:domain_error_handler] [exceptions.py:payload_too_large_handler] [exceptions.py:validation_error_handler]
- client() builds the Gemini client. ask_json(client, model, prompt, image, schema) returns the reply parsed into a Pydantic model. shrink(photo) returns a smaller JPEG. [gemini.py:client] [gemini.py:ask_json] [gemini.py:shrink]
- is_overloaded(exc) detects a 5xx from the model (500 to 504). is_rate_limited(exc) detects a 429. Both also check the wrapped causes of the error. [gemini.py:is_overloaded] [gemini.py:is_rate_limited] [gemini.py:_chain]
- models.py exports Base and the model modules advisory, identity, inventory, notification and recognition. [models.py:Base] `[models.py:__all__]`
- Limit(max_hits, window_seconds, message) is a reusable fixed-window counter with hit(key). RateLimitMiddleware applies the per-IP limits. bucket(method, path) picks the limit. [rate_limit.py:Limit] [rate_limit.py:Limit.hit] [rate_limit.py:RateLimitMiddleware] [rate_limit.py:bucket]
- hash_password and verify_password handle passwords. create_access_token and read_access_token handle JWTs. [security.py:hash_password] [security.py:verify_password] [security.py:create_access_token] [security.py:read_access_token]

## Invariants
- A request body may be at most 1 MiB. Only the photo routes may be larger: scan_max_bytes (default 10 MiB) plus 64 KiB. A new route that takes a photo must be added to PHOTO_ROUTES; a test compares the list with the API schema. [body_limit.py:DEFAULT_MAX] [body_limit.py:MULTIPART_SLACK] [body_limit.py:PHOTO_ROUTES]
- A Content-Length that is too large or not a number gets a 413 before any byte is read. A body without one is counted chunk by chunk and stopped at the limit. [body_limit.py:BodyLimitMiddleware]
- PayloadTooLarge must stay an HTTPException. FastAPI re-raises those from body parsing, while other exceptions there would become a 400. [exceptions.py:PayloadTooLarge]
- The app refuses to start when env is production and auth_dev_fallback is true. [config.py:_no_dev_fallback_in_production]
- Daily quotas per user: 30 scans, 50 chat messages, 30 meal photos. Whole-server daily quotas: 200 scans, 200 meal photos (the same setting) and 100 chat messages, and ai_server_daily_limit (default 450) for every Gemini request together. These are only defined here; other code applies them. [config.py:scan_daily_limit] [config.py:chat_daily_limit] [config.py:meal_daily_limit] [config.py:scan_server_daily_limit] [config.py:chat_server_daily_limit] [config.py:ai_server_daily_limit]
- Per-IP limits per minute by default: 5 sign-in requests, 10 heavy AI requests, 300 other requests. New accounts are set to 5 per IP an hour. [config.py:rate_limit_auth_per_minute] [config.py:rate_limit_heavy_per_minute] [config.py:rate_limit_default_per_minute] [config.py:register_hourly_limit]
- The auth limit covers POST login, register and google; forgot-password and reset-password count in their own bucket. The heavy limit covers POST on vision/scans, meals/analyze, cook/picks, shopping/ideas and assistant messages. Every other /api/v1 route (auth/refresh too, and the freshness check, which runs on this server's CPU) uses the default limit. [rate_limit.py:_AUTH_PATHS] [rate_limit.py:_RESET_PATHS] [rate_limit.py:_HEAVY] [rate_limit.py:bucket]
- OPTIONS requests, /api/v1/health and paths outside /api/v1/ are never rate limited. [rate_limit.py:bucket]
- A full window gives 429 with code rate_limited; the middleware also sends Retry-After 60. Refused requests are not counted. [rate_limit.py:Limit.hit] [rate_limit.py:RateLimitMiddleware]
- check(key, cost) and check_all(*uses) raise 429 without counting, for a request that may still fail its own checks. spend counts one request against several limits, or against none when any of them is full, so a 429 from a server-wide limit does not use up the user's own. AI_CALLS counts every Gemini request of the server; a chat message costs CHAT_CALLS (4). [rate_limit.py:spend] [rate_limit.py:AI_CALLS] [rate_limit.py:CHAT_CALLS]
- Rate-limit counters live in process memory and reset on restart. With several workers each process would count alone. Finished windows are dropped once there are more than 10,000 keys. [rate_limit.py:_MAX_KEYS] [rate_limit.py:Limit]
- Use cases must commit explicitly. Anything not committed is rolled back when the request session closes. [deps.py:get_session]
- A Bearer token is used before the session cookie. Any token that is sent must be valid, and its user must still exist, else 401. [deps.py:get_current_user_id]
- The demo user is used only when no token is sent and auth_dev_fallback is on. If the demo user is missing, the answer is 401. [deps.py:get_current_user_id]
- Page size must be 1 to 100 and the offset must be 0 or more. [deps.py:PageLimit] [deps.py:PageOffset]
- Constraint names follow a fixed convention, so Alembic autogenerate stays stable. [db.py:NAMING]
- The pool keeps 10 connections plus 20 overflow. A request waits at most 15 s for one, and connecting times out after 5 s. The test env uses NullPool. [db.py:engine]
- Database sessions run in settings.timezone, so casting a timestamp to a date gives the users' day. The process time zone is set too, but only where tzset exists (not on Windows). [db.py:engine] [config.py:timezone]
- Objects stay readable after a commit, because expire_on_commit is false. [db.py:SessionLocal]
- Call publish only after the change is committed. Each subscriber queue holds 100 messages, and a full queue silently misses the event. [events.py:publish] [events.py:stream]
- The event feed works with one backend process only. An idle stream gets a ping comment every 25 seconds. [events.py:_subscribers] [events.py:PING_SECONDS]
- Domain errors return detail plus a stable code. Validation errors (422) return only loc, msg and type; the rejected input is left out so a password is never echoed. [exceptions.py:domain_error_handler] [exceptions.py:validation_error_handler]
- Validation messages are Vietnamese when Accept-Language starts with vi, otherwise English. Unknown error types keep Pydantic's English text. [exceptions.py:validation_error_handler] [exceptions.py:_MESSAGES] [exceptions.py:_message]
- The Gemini SDK's own retry is off. ask_json retries only overload errors, after 2 s and then 5 s, so at most 3 tries. A 429 is never retried. [gemini.py:client] [gemini.py:RETRY_DELAYS] [gemini.py:ask_json]
- Photos are sent to Gemini as JPEG, at most 1024 px on a side, quality 80, and placed before the text prompt. Resizing runs in a thread. [gemini.py:PHOTO_SIDE] [gemini.py:shrink] [gemini.py:ask_json]
- An empty Gemini reply raises ValueError. Otherwise the reply must validate against the given schema. [gemini.py:ask_json]
- Access tokens are HS256 JWTs with sub and exp, valid for jwt_expire_minutes (default 15). They are not checked against the database sessions: after a sign-out a copied one still works until it expires. A bad or expired token becomes Unauthorized. [security.py:create_access_token] [security.py:read_access_token] [security.py:_ALGORITHM]
- Refresh sessions last refresh_expire_days (default 30) from their last use. SMTP settings (smtp_host, smtp_port, smtp_user, smtp_password) are for the password-reset mail. [config.py:refresh_expire_days] [config.py:smtp_user]
- A new context's models must be imported in models.py, or Alembic autogenerate will not see its tables. `[models.py:__all__]`

## Side Effects
- Importing config reads the environment and .env. On POSIX it also sets TZ for the process. [config.py:settings]
- Importing db creates the engine object and its pool settings. [db.py:engine]
- Auth checks read the users table; nothing is written. [deps.py:get_current_user_id] [deps.py:get_current_household_id]
- Keeps live-event subscriber queues in process memory, removed when a stream ends. [events.py:_subscribers]
- Keeps rate-limit counters in process memory. [rate_limit.py:Limit]
- Calls the Google Gemini API and logs a warning on each overload retry. [gemini.py:ask_json]

## Verification
- Run: `cd backend && uv run pytest tests/test_limits.py tests/test_rate_limit.py tests/test_events.py tests/test_security.py`
- Full check: `cd backend && uv run ruff check . && uv run mypy . && uv run pytest --cov`
- The API tests need the PostgreSQL database that `DATABASE_URL` points to.
