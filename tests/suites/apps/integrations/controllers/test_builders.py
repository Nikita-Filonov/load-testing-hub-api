from types import SimpleNamespace

import pytest

from apps.integrations.controllers.integrations.builders import build_integration_url
from apps.integrations.schema.integrations.builders import BuildIntegrationURLRequest
from config import Settings
from infrastructure.postgres.models.integrations import IntegrationsModel
from services.integrations.system import IntegrationSystemType
from services.integrations.url_builder import IntegrationURLService


def test_omitted_time_bounds_match_explicit_none(
    integration_model: IntegrationsModel,
) -> None:
    integration_model.url_template = "{base_url}/app?from={from_time}&to={to_time}"
    base_url = "https://kibana.example.com"

    assert integration_model.get_ready_url(
        base_url=base_url
    ) == integration_model.get_ready_url(
        base_url=base_url, from_time=None, to_time=None
    )


@pytest.mark.parametrize(
    ("system_type", "template", "expected"),
    [
        (
            IntegrationSystemType.KIBANA,
            "{base_url}/app?from={from_time}&to={to_time}",
            "https://kibana.example.com/app?from=2026-09-27T10:00:00.000Z&to=2026-09-27T10:05:00.000Z",
        ),
        (
            IntegrationSystemType.GRAFANA,
            "{base_url}/app?from={from_time}&to={to_time}",
            "https://grafana.example.com/app?from=1790503200000&to=1790503500000",
        ),
        (
            IntegrationSystemType.KUBERNETES,
            "{base_url}/app",
            "https://kubernetes.example.com/app",
        ),
    ],
)
async def test_integration_url_uses_system_specific_time_format(
    system_type: IntegrationSystemType,
    template: str,
    expected: str,
    integration_settings: Settings,
    integration_model: IntegrationsModel,
    integrations_repository: SimpleNamespace,
    load_test_results_repository: SimpleNamespace,
) -> None:
    integration_model.url_template = template
    request = BuildIntegrationURLRequest(
        systemType=system_type, integrationId=4, loadTestResultId=11
    )

    response = await build_integration_url(
        request=request,
        service=IntegrationURLService(
            settings=integration_settings,
            integrations=integrations_repository,
            load_test_results=load_test_results_repository,
        ),
    )

    assert str(response.integration_url) == expected
    integrations_repository.get_by_id.assert_awaited_once_with(integration_id=4)
    if system_type == IntegrationSystemType.KUBERNETES:
        load_test_results_repository.get_by_id.assert_not_awaited()
    else:
        load_test_results_repository.get_by_id.assert_awaited_once_with(load_test_result_id=11)
