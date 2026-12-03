import asyncio
from uuid import uuid4

import pytest
from httpx2 import ASGITransport, AsyncClient
from sqlalchemy import delete, event, func, select
from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import (
    AsyncConnection,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from infrastructure.postgres.client import PostgresSession, get_postgres_session_factory
from infrastructure.postgres.models import (
    CompareSettingsModel,
    ScenarioSettingsModel,
    ScenariosModel,
    ServicesModel,
)
from infrastructure.postgres.repositories.compare_settings import (
    CompareSettingsRepository,
)
from infrastructure.postgres.repositories.method_results import (
    MethodResultsRepository,
    get_method_results_repository,
)
from infrastructure.postgres.repositories.scenario_settings import (
    ScenarioSettingsRepository,
    get_scenario_settings_repository,
)
from infrastructure.postgres.repositories.services import ServicesRepository
from main import app
from tests.fixtures.public_api import SERVICE, Workload, create_scenario, create_service

pytestmark = pytest.mark.integration


class InjectedFailure(RuntimeError):
    pass


async def test_scenario_creation_rolls_back_if_settings_creation_fails(
    api_client: AsyncClient,
    api_database: AsyncConnection,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    service = await create_service(api_client)

    class FailingScenarioSettings(ScenarioSettingsRepository):
        async def get_or_create(self, scenario_id: int) -> ScenarioSettingsModel:
            raise InjectedFailure("settings write failed")

    def failing_repository(session: PostgresSession) -> ScenarioSettingsRepository:
        return FailingScenarioSettings(session)

    monkeypatch.setitem(
        app.dependency_overrides, get_scenario_settings_repository, failing_repository
    )

    with pytest.raises(InjectedFailure, match="settings write failed"):
        await create_scenario(client=api_client, service_id=service["id"])

    scenarios = await api_database.scalar(
        select(func.count())
        .select_from(ScenariosModel)
        .where(
            ScenariosModel.service_id == service["id"],
        )
    )
    assert scenarios == 0


async def test_service_deletion_rolls_back_all_earlier_steps(
    api_client: AsyncClient,
    workload: Workload,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class FailingMethodResults(MethodResultsRepository):
        async def delete(
            self,
            service_id: int | None = None,
            scenario_id: int | None = None,
            load_test_result_id: int | None = None,
        ) -> None:
            raise InjectedFailure("method results write failed")

    def failing_repository(session: PostgresSession) -> MethodResultsRepository:
        return FailingMethodResults(session)

    monkeypatch.setitem(
        app.dependency_overrides, get_method_results_repository, failing_repository
    )

    with pytest.raises(InjectedFailure, match="method results write failed"):
        await api_client.delete(f"services/{workload.service_id}")

    service = await api_client.get(f"services/{workload.service_id}")
    scenario = await api_client.get(f"scenarios/{workload.scenario_id}")
    assert service.json()["service"]["numberOfScenarios"] == 1
    assert service.json()["service"]["numberOfLoadTestResults"] == 2
    assert scenario.json()["scenario"]["id"] == workload.scenario_id


async def test_commit_failure_happens_before_success_is_sent(
    api_client: AsyncClient,
    api_database: AsyncConnection,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail_commit(_session) -> None:
        raise InjectedFailure("commit failed")

    class FailingCommitSession(AsyncSession):
        def __init__(self, **kwargs):
            super().__init__(**kwargs)
            event.listen(self.sync_session, "before_commit", fail_commit)

    factory = async_sessionmaker(
        api_database,
        class_=FailingCommitSession,
        expire_on_commit=False,
        autoflush=False,
        join_transaction_mode="create_savepoint",
    )
    monkeypatch.setitem(
        app.dependency_overrides, get_postgres_session_factory, lambda: factory
    )
    transport = ASGITransport(app=app, raise_app_exceptions=False)
    async with AsyncClient(
        transport=transport, base_url=str(api_client.base_url)
    ) as browser:
        response = await browser.post("services", json=SERVICE)

    assert response.status_code == 500
    count = await api_database.scalar(
        select(func.count())
        .select_from(ServicesModel)
        .where(
            ServicesModel.name == SERVICE["name"],
        )
    )
    assert count == 0


async def test_concurrent_first_access_creates_one_settings_record(
    migrated_postgres: URL,
) -> None:
    engine = create_async_engine(migrated_postgres)
    factory = async_sessionmaker(engine, expire_on_commit=False)
    both_read_missing = asyncio.Barrier(2)

    class ConcurrentSettingsSession(AsyncSession):
        async def get(self, entity, ident, **kwargs):
            result = await super().get(entity, ident, **kwargs)
            if entity is CompareSettingsModel and result is None:
                await both_read_missing.wait()
            return result

    service_id = None
    try:
        async with factory.begin() as session:
            service = await ServicesRepository(session=session).create(
                {**SERVICE, "name": f"Race {uuid4().hex}"}
            )
            service_id = service.id

        race_factory = async_sessionmaker(
            engine, class_=ConcurrentSettingsSession, expire_on_commit=False
        )

        async def read_settings() -> CompareSettingsModel:
            async with race_factory.begin() as session:
                return await CompareSettingsRepository(session=session).get_or_create(
                    service_id
                )

        first, second = await asyncio.wait_for(
            asyncio.gather(read_settings(), read_settings()), timeout=10
        )

        assert first.service_id == second.service_id == service_id
        assert first.weights == second.weights
        async with factory() as session:
            count = await session.scalar(
                select(func.count())
                .select_from(CompareSettingsModel)
                .where(
                    CompareSettingsModel.service_id == service_id,
                )
            )
            assert count == 1
    finally:
        if service_id is not None:
            async with factory.begin() as session:
                await session.execute(
                    delete(ServicesModel).where(ServicesModel.id == service_id)
                )
        await engine.dispose()
