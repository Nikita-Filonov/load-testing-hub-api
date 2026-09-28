from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest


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
