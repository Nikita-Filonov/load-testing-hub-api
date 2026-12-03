import asyncio
import os
from collections.abc import AsyncIterator, Iterator
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from httpx2 import ASGITransport, AsyncClient
from sqlalchemy.engine import URL, make_url
from sqlalchemy.ext.asyncio import (
    AsyncConnection,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.pool import NullPool

from config import DatabaseClientConfig, Settings, get_settings
from infrastructure.postgres.client import get_postgres_session_factory
from main import app

ROOT = Path(__file__).resolve().parents[2]


async def execute_database_ddl(url: URL, statement: str) -> None:
    engine = create_async_engine(url, isolation_level="AUTOCOMMIT", poolclass=NullPool)
    try:
        async with engine.connect() as connection:
            await connection.exec_driver_sql(statement)
    finally:
        await engine.dispose()


@pytest.fixture(scope="session")
def migrated_postgres() -> Iterator[URL]:
    dsn = os.environ.get("HUB_TEST_POSTGRES_DSN")
    if not dsn:
        pytest.skip("Set HUB_TEST_POSTGRES_DSN to run the PostgreSQL API tests")

    admin_url = make_url(dsn)
    database = f"hub_api_test_{uuid4().hex}"
    test_url = admin_url.set(database=database)
    database_config = DatabaseClientConfig(
        driver=test_url.drivername,
        username=test_url.username or "",
        password=test_url.password or "",
        host=test_url.host or "",
        port=test_url.port or 5432,
        database=database,
    )
    settings = Settings(_env_file=None, postgres=database_config)
    alembic = Config(str(ROOT / "alembic.ini"))
    alembic.set_main_option("script_location", str(ROOT / "migrations"))
    alembic.set_main_option("path_separator", "os")

    asyncio.run(
        execute_database_ddl(url=admin_url, statement=f'CREATE DATABASE "{database}"')
    )
    try:
        with patch("config.get_settings", return_value=settings):
            command.upgrade(alembic, "head")
        yield test_url
    finally:
        asyncio.run(
            execute_database_ddl(url=admin_url, statement=f'DROP DATABASE "{database}"')
        )


@pytest.fixture
async def api_database(migrated_postgres: URL) -> AsyncIterator[AsyncConnection]:
    engine = create_async_engine(migrated_postgres, poolclass=NullPool)
    try:
        async with engine.connect() as connection:
            transaction = await connection.begin()
            try:
                yield connection
            finally:
                await transaction.rollback()
    finally:
        await engine.dispose()


@pytest.fixture
async def api_client(api_database: AsyncConnection) -> AsyncIterator[AsyncClient]:
    # Request transactions release savepoints inside the test's transaction.
    session_factory = async_sessionmaker(
        api_database,
        expire_on_commit=False,
        autoflush=False,
        join_transaction_mode="create_savepoint",
    )

    settings = Settings(
        _env_file=None,
        grafana_url="https://grafana.example.test/",
        kibana_url="https://kibana.example.test/",
        kubernetes_url="https://kubernetes.example.test/",
    )
    previous_overrides = app.dependency_overrides.copy()
    app.dependency_overrides.update(
        {
            get_postgres_session_factory: lambda: session_factory,
            get_settings: lambda: settings,
        }
    )
    try:
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://testserver/api/v1/"
        ) as client:
            yield client
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)
