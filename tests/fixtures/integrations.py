from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from config import Settings
from infrastructure.postgres.models.integrations import IntegrationsModel


@pytest.fixture
def integration_model() -> IntegrationsModel:
    return IntegrationsModel(
        id=4,
        name="Dashboard",
        service_id=7,
        system_type="KIBANA",
        environment_type="INTERNAL",
        order_index=2,
        url_template="{base_url}/app?from={from_time}&to={to_time}",
    )


@pytest.fixture
def integrations_repository(integration_model: IntegrationsModel) -> SimpleNamespace:
    return SimpleNamespace(
        get_by_id=AsyncMock(return_value=integration_model),
        filter=AsyncMock(return_value=[integration_model]),
        create=AsyncMock(return_value=integration_model),
        update=AsyncMock(return_value=integration_model),
        delete=AsyncMock(),
    )


@pytest.fixture
def integration_settings() -> Settings:
    return Settings(
        _env_file=None,
        kibana_url="https://kibana.example.com/",
        grafana_url="https://grafana.example.com/",
        kubernetes_url="https://kubernetes.example.com/",
    )
