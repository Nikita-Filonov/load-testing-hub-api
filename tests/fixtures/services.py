from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from services.catalog.load_test_services import LoadTestServiceCatalog


@pytest.fixture
def service_record() -> SimpleNamespace:
    return SimpleNamespace(
        id=7,
        url="https://service.example.com",
        name="Example service",
        cluster="production",
        namespace="load-tests",
        number_of_scenarios=2,
        number_of_load_test_results=5,
    )


@pytest.fixture
def services_repository(service_record: SimpleNamespace) -> SimpleNamespace:
    return SimpleNamespace(
        get_by_id=AsyncMock(return_value=service_record),
        filter=AsyncMock(return_value=[service_record]),
        create=AsyncMock(return_value=service_record),
        update=AsyncMock(return_value=service_record),
        delete=AsyncMock(),
    )


@pytest.fixture
def load_test_service_catalog(
    services_repository: SimpleNamespace,
    scenarios_repository: SimpleNamespace,
    integrations_repository: SimpleNamespace,
    method_results_repository: SimpleNamespace,
    load_test_results_repository: SimpleNamespace,
) -> LoadTestServiceCatalog:
    return LoadTestServiceCatalog(
        services=services_repository,
        scenarios=scenarios_repository,
        integrations=integrations_repository,
        method_results=method_results_repository,
        load_test_results=load_test_results_repository,
    )
