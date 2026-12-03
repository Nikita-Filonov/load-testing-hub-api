from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from apps.services.schema.scenarios import ScenarioTag
from services.catalog.scenarios import ScenarioService
from tests.fixtures.domain import Record, metric_values


@pytest.fixture
def scenario_record() -> SimpleNamespace:
    return SimpleNamespace(
        id=12,
        name="Baseline",
        tags=[ScenarioTag.LATEST],
        version="v1",
        file="baseline.py",
        ratio_total=[],
        ratio_per_class=[],
        number_of_users=10,
        runtime_duration="5m",
    )


@pytest.fixture
def scenarios_repository(scenario_record: SimpleNamespace) -> SimpleNamespace:
    return SimpleNamespace(
        create=AsyncMock(return_value=scenario_record),
        delete=AsyncMock(),
    )


@pytest.fixture
def scenario_settings_record() -> Record:
    return Record(
        scenario_id=12,
        result_settings=metric_values(
            requests_per_second=80, average_response_time=120
        ),
        methods_settings=[
            {
                **metric_values(requests_per_second=80, average_response_time=120),
                "method": "GET /api/tests",
                "protocol": "http",
            }
        ],
    )


@pytest.fixture
def scenario_settings_repository(scenario_settings_record: Record) -> SimpleNamespace:
    return SimpleNamespace(
        get_or_create=AsyncMock(return_value=scenario_settings_record)
    )


@pytest.fixture
def scenario_service(
    scenarios_repository: SimpleNamespace,
    scenario_settings_repository: SimpleNamespace,
    method_results_repository: SimpleNamespace,
    load_test_results_repository: SimpleNamespace,
) -> ScenarioService:
    return ScenarioService(
        scenarios=scenarios_repository,
        settings=scenario_settings_repository,
        method_results=method_results_repository,
        load_test_results=load_test_results_repository,
    )
