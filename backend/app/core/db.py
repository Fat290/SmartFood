import uuid
from datetime import datetime

from sqlalchemy import DateTime, MetaData, func, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy.pool import NullPool

from app.core.config import settings

# Stable constraint names, so Alembic autogenerate produces the same migration every time
NAMING = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING)


class UUIDPk:
    """UUID primary key, generated in Python and, for raw inserts, by Postgres (gen_random_uuid, built in since 13)."""

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4, server_default=text("gen_random_uuid()"))


def created_at() -> Mapped[datetime]:
    return mapped_column(DateTime(timezone=True), server_default=func.now())


def one_of(column: str, values: tuple[str, ...]) -> str:
    """SQL for a CHECK that keeps a VARCHAR status column to its allowed values."""
    return f"{column} IN ({', '.join(repr(v) for v in values)})"


# Tests open a new event loop per test; pooled asyncpg connections belong to one loop, so tests do not pool
engine = create_async_engine(
    settings.database_url,
    pool_pre_ping=True,
    # CAST(timestamptz AS date) in the reports uses the session zone: the users' day, whatever the database server's is
    # timeout: a database that accepts the socket but never answers (a stuck Docker proxy) fails in 5 s, not asyncpg's 60
    connect_args={"server_settings": {"timezone": settings.timezone}, "timeout": 5},
    # At most 30 connections (10 kept + 20 burst); a request waits 15 s for one, then fails instead of piling up
    **({"poolclass": NullPool} if settings.env == "test" else {"pool_size": 10, "max_overflow": 20, "pool_timeout": 15}),
)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
