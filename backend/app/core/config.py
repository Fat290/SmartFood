import os
import time
from typing import Literal, Self

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All runtime configuration, read from the environment or backend/.env (backend/CLAUDE.md: zero hardcoded configs)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    env: Literal["development", "test", "production"] = "development"
    # "Today" for days left, the calendar, reports and reminders: the users' zone, not the server's (Docker runs UTC)
    timezone: str = "Asia/Ho_Chi_Minh"
    database_url: str
    jwt_secret: str
    # The access token is short: it cannot be taken back. The refresh token renews it and lives in the database, where
    # signing out deletes it; each use starts its days again, so only a browser unused that long signs in again
    jwt_expire_minutes: int = 15
    refresh_expire_days: int = 30
    cors_origins: list[str] = []
    # Dev only: also allow origins matching this regex, e.g. a phone on the Wi-Fi opening http://192.168.x.x:3000
    cors_origin_regex: str | None = None
    # Dev only: a request without a token acts as the seeded demo user, so the frontend works before it has a login
    auth_dev_fallback: bool = False
    demo_user_email: str = "demo@example.com"
    # Google sign-in: the OAuth web client id (same value as the frontend's NEXT_PUBLIC_GOOGLE_CLIENT_ID); empty = off
    google_client_id: str | None = None
    # Mail for the password-reset code (STARTTLS). Gmail: a 16-letter app password, no spaces, not the account's own.
    # Empty user or password = no "Forgot password" in production; in development the code goes to the server log
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None

    # Recognition (vision). Empty keys fall back: no GEMINI_API_KEY -> mock inference, no CLOUDINARY_URL -> local files
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-3.5-flash-lite"  # free tier: 15 requests a minute, 500 a day (4-hydrogen: 5 and 20)
    gemini_timeout_seconds: float = 90
    gemini_embedding_model: str = "gemini-embedding-2"  # RAG embeddings at 768 dims (food_knowledge_chunks)
    cloudinary_url: str | None = None  # cloudinary://<api_key>:<api_secret>@<cloud_name>
    media_dir: str = "media"  # local fallback storage, served at /media (dev only)
    public_base_url: str = "http://localhost:8000"  # how the browser reaches /media
    scan_max_bytes: int = 10 * 1024 * 1024
    # Per user per 24 h, so one account cannot use up the shared Gemini quota (free tier: 500 requests a day)
    scan_daily_limit: int = 30
    chat_daily_limit: int = 50  # kitchen assistant messages; one message can take several model calls (tools)
    meal_daily_limit: int = 30  # dish photos read by Gemini for the meal log, per user per 24 h
    # Whole server per 24 h: new accounts would otherwise multiply the per-user limits above. Together they exceed the
    # free tier's 500 a day (dish photos share the scans' number), so AI_SERVER_DAILY_LIMIT caps them all; raise with billing
    scan_server_daily_limit: int = 200
    chat_server_daily_limit: int = 100
    # All Gemini requests of the server per 24 h, on top of the limits above (app/core/rate_limit.py AI_CALLS)
    ai_server_daily_limit: int = 450
    register_hourly_limit: int = 5  # new accounts per client IP an hour (behind Caddy: set FORWARDED_ALLOW_IPS)
    # Requests per client IP a minute (app/core/rate_limit.py): sign-in / register, the AI calls, everything else
    rate_limit_auth_per_minute: int = 5
    rate_limit_heavy_per_minute: int = 10
    rate_limit_default_per_minute: int = 300
    # Photo analyses at once (the model server or, later, the ONNX models on this machine) and how long one may take
    inference_concurrency: int = 2
    inference_timeout_seconds: float = 60  # 30 cut off a slow free-tier Gemini cross-check (2026-12-04 log: TimeoutError)
    # Folder with the freshness classifiers (classifier_<branch>.json + ONNX, ml/models_onnx); empty = no freshness tab
    onnx_models_dir: str | None = None
    open_food_facts_url: str = "https://world.openfoodfacts.org"  # barcode lookups (inventory)
    # Web Push (UC4). Make keys with `uv run python -m scripts.gen_vapid`; empty = reminders stay in-app only.
    # The subject is how push services reach whoever runs the server: mailto:<address> or an https URL
    vapid_public_key: str | None = None
    vapid_private_key: str | None = None
    vapid_subject: str = "mailto:admin@example.com"

    @model_validator(mode="after")
    def _no_dev_fallback_in_production(self) -> Self:
        if self.env == "production" and self.auth_dev_fallback:
            raise ValueError("AUTH_DEV_FALLBACK must be false when ENV=production: it would let anyone act as the demo user")
        return self


settings = Settings()  # type: ignore[call-arg]  # required values come from the environment, not from defaults

# date.today() and datetime.now() read the process zone. POSIX only; a Windows dev machine already runs on local time
if hasattr(time, "tzset"):
    os.environ["TZ"] = settings.timezone
    time.tzset()
