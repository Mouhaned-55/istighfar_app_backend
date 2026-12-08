"""Test setup.

Tests run against a separate database (`istighfar_test`), never the real one.
Before every test the table is emptied and the 5 default adhkar are put back,
so each test starts from the same known state.
"""

import asyncio
from collections.abc import AsyncIterator, Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import insert, text
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.adhkar.defaults import DEFAULT_ADHKAR
from app.adhkar.models import DhikrModel
from app.config import settings
from app.database import Base, get_session
from main import app

TEST_DB_NAME = "istighfar_test"

# Same server, user and password as the real database; only the name differs.
real_url = make_url(settings.database_url)
test_url = real_url.set(database=TEST_DB_NAME)
assert real_url.database != TEST_DB_NAME, "tests must not use the real database"

# NullPool = open a new connection each time. Simpler and safe for tests.
test_engine = create_async_engine(test_url, poolclass=NullPool)
session_for_tests = async_sessionmaker(test_engine, expire_on_commit=False)


async def create_test_database() -> None:
    """Create the test database (first run only) and its tables."""
    admin_engine = create_async_engine(
        real_url, isolation_level="AUTOCOMMIT", poolclass=NullPool
    )
    async with admin_engine.connect() as connection:
        exists = await connection.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"),
            {"name": TEST_DB_NAME},
        )
        if not exists:
            await connection.execute(text(f'CREATE DATABASE "{TEST_DB_NAME}"'))
    await admin_engine.dispose()

    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)


async def reset_adhkar() -> None:
    """Empty the table, restart ids at 1, and insert the default adhkar."""
    rows = [
        {"text": text_, "transliteration": transliteration}
        for text_, transliteration in DEFAULT_ADHKAR
    ]
    async with test_engine.begin() as connection:
        await connection.execute(text("TRUNCATE TABLE adhkar RESTART IDENTITY"))
        await connection.execute(insert(DhikrModel), rows)


async def get_test_session() -> AsyncIterator[AsyncSession]:
    """Replaces `get_session` during tests: same job, test database."""
    async with session_for_tests() as session:
        yield session


@pytest.fixture(scope="session", autouse=True)
def test_database() -> None:
    # Runs once, before the first test.
    asyncio.run(create_test_database())


@pytest.fixture
def client() -> Iterator[TestClient]:
    # Runs before every test.
    asyncio.run(reset_adhkar())
    app.dependency_overrides[get_session] = get_test_session
    yield TestClient(app)
    app.dependency_overrides.clear()
