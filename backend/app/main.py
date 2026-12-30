from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import APIRouter, FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.routing import APIRoute
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from app.core.body_limit import BodyLimitMiddleware
from app.core.config import settings
from app.core.db import SessionLocal
from app.core.deps import SessionDep
from app.core.exceptions import (
    DomainError,
    PayloadTooLarge,
    domain_error_handler,
    payload_too_large_handler,
    validation_error_handler,
)
from app.core.rate_limit import RateLimitMiddleware
from app.modules.advisory.infrastructure import scheduler
from app.modules.advisory.interfaces.assistant_router import router as assistant_router
from app.modules.advisory.interfaces.cook_router import router as cook_router
from app.modules.advisory.interfaces.ideas_router import router as ideas_router
from app.modules.advisory.interfaces.meals_router import router as meals_router
from app.modules.advisory.interfaces.plan_router import router as plan_router
from app.modules.advisory.interfaces.router import recipes_router
from app.modules.advisory.interfaces.router import router as advisory_router
from app.modules.identity.interfaces.router import (
    auth_router,
    households_router,
    users_router,
)
from app.modules.inventory.interfaces.router import (
    catalog_router,
    inventory_router,
    storage_router,
)
from app.modules.inventory.interfaces.shopping_router import (
    barcode_router,
    reports_router,
    shopping_router,
)
from app.modules.notification.interfaces.router import router as notifications_router
from app.modules.recognition.application.use_cases import fail_interrupted
from app.modules.recognition.infrastructure.repository import SqlScanRepository
from app.modules.recognition.interfaces.router import router as vision_router


def operation_id(route: APIRoute) -> str:
    """`<tag>_<function>`, e.g. inventory_list_entries -> `inventoryListEntries` in the TypeScript SDK. The tag prefix
    keeps names unique when two modules both have a `list_items`."""
    return f"{route.tags[0]}_{route.name}" if route.tags else route.name


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    # Hourly reminders (UC4) and the scans the last process left unfinished; not under tests, which call the use cases
    jobs = None
    if settings.env != "test":
        async with SessionLocal() as session:
            await fail_interrupted(SqlScanRepository(session))
        jobs = scheduler.start()
    yield
    if jobs:
        jobs.shutdown(wait=False)


app = FastAPI(
    lifespan=lifespan,
    title="Smart Food Guardian API",
    version="0.1.0",
    description="Fridge inventory, freshness scanning and use-first advice. All routes are under /api/v1.",
    generate_unique_id_function=operation_id,
    # Production hides /docs, /redoc and /openapi.json: no map of the API for strangers. The frontend types are made
    # from scripts.export_openapi, which calls app.openapi() directly and does not need the route
    docs_url=None if settings.env == "production" else "/docs",
    redoc_url=None if settings.env == "production" else "/redoc",
    openapi_url=None if settings.env == "production" else "/openapi.json",
)
# Starlette runs the last added middleware first: CORS outermost, so 413 and 429 answers carry its headers too
# (otherwise the browser reports a CORS error instead of the real status)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(BodyLimitMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_origin_regex=settings.cors_origin_regex,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_exception_handler(DomainError, domain_error_handler)
app.add_exception_handler(PayloadTooLarge, payload_too_large_handler)
app.add_exception_handler(RequestValidationError, validation_error_handler)

api = APIRouter(prefix="/api/v1")


@api.get("/health", tags=["system"])
async def health(session: SessionDep) -> dict[str, str]:
    """Deployment probe: the API is up and the database answers."""
    await session.execute(text("SELECT 1"))
    return {"status": "ok"}


for router in (
    auth_router,
    users_router,
    households_router,
    storage_router,
    catalog_router,
    inventory_router,
    reports_router,
    ideas_router,
    shopping_router,
    barcode_router,
    vision_router,
    advisory_router,
    recipes_router,
    assistant_router,
    meals_router,
    cook_router,
    plan_router,
    notifications_router,
):
    api.include_router(router)
app.include_router(api)

# Local photo storage when CLOUDINARY_URL is empty (dev only); Cloudinary URLs are absolute and skip this
Path(settings.media_dir).mkdir(parents=True, exist_ok=True)
app.mount("/media", StaticFiles(directory=settings.media_dir), name="media")
