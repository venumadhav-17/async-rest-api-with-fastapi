"""
Database configuration.

Uses SQLAlchemy's async engine with SQLite (via the aiosqlite driver).
Swap DATABASE_URL with a PostgreSQL async URL
(e.g. postgresql+asyncpg://user:pass@host/db) to run against Postgres
without changing any other code.
"""

import os

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

# Falls back to a local SQLite file when DATABASE_URL isn't set (e.g. plain
# `uvicorn app.main:app` on a laptop). docker-compose.yml overrides this
# with a Postgres URL for containerized runs.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./tasks.db")

engine = create_async_engine(DATABASE_URL, echo=False, future=True)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Base class for all ORM models."""
    pass


async def init_db() -> None:
    """Create all tables. Called once on application startup."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_db():
    """FastAPI dependency that yields a scoped async DB session."""
    async with AsyncSessionLocal() as session:
        yield session
