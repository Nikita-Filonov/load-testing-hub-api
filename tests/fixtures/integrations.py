from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from config import Settings
from services.postgres.models.integrations import IntegrationsModel


@pytest.fixture
def integration_model() -> IntegrationsModel:
    return IntegrationsModel(url_template="{base_url}/app?from={from_time}&to={to_time}")


@pytest.fixture
def integrations_repository(integration_model: IntegrationsModel) -> SimpleNamespace:
    return SimpleNamespace(
        get_by_id=AsyncMock(return_value=integration_model),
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
