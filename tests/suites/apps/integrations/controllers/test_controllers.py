from types import SimpleNamespace

from apps.integrations.constants.integrations.environment import (
    IntegrationEnvironmentType,
)
from apps.integrations.controllers.integrations.controllers import (
    create_integration,
    delete_integration,
    get_integration,
    get_integrations,
    get_short_integrations,
    update_integration,
)
from apps.integrations.schema.integrations.controllers import (
    CreateIntegrationRequest,
    GetIntegrationsQuery,
    UpdateIntegrationRequest,
)
from services.integrations.service import IntegrationService
from services.integrations.system import IntegrationSystemType


async def test_integration_reads_return_full_and_short_views(
    integrations_repository: SimpleNamespace,
) -> None:
    query = GetIntegrationsQuery(serviceId=7)

    single = await get_integration(
        integration_id=4,
        service=IntegrationService(integrations=integrations_repository),
    )
    full = await get_integrations(
        query=query, service=IntegrationService(integrations=integrations_repository)
    )
    short = await get_short_integrations(
        query=query, service=IntegrationService(integrations=integrations_repository)
    )

    integrations_repository.get_by_id.assert_awaited_once_with(integration_id=4)
    assert integrations_repository.filter.await_count == 2
    assert all(
        call.kwargs == {"service_id": 7}
        for call in integrations_repository.filter.await_args_list
    )
    assert (
        single.integration.url_template
        == "{base_url}/app?from={from_time}&to={to_time}"
    )
    assert full.integrations[0].order_index == 2
    assert short.integrations[0].name == "Dashboard"


async def test_create_integration_serializes_aliases_and_enums(
    integrations_repository: SimpleNamespace,
) -> None:
    request = CreateIntegrationRequest(
        name="Dashboard",
        serviceId=7,
        systemType=IntegrationSystemType.KIBANA,
        environmentType=IntegrationEnvironmentType.INTERNAL,
        orderIndex=2,
        urlTemplate="{base_url}/app",
    )

    response = await create_integration(
        request=request,
        service=IntegrationService(integrations=integrations_repository),
    )

    integrations_repository.create.assert_awaited_once_with(
        data={
            "name": "Dashboard",
            "service_id": 7,
            "system_type": "KIBANA",
            "order_index": 2,
            "url_template": "{base_url}/app",
            "environment_type": "INTERNAL",
        }
    )
    assert response.integration.id == 4


async def test_update_integration_only_sends_requested_fields(
    integrations_repository: SimpleNamespace,
) -> None:
    response = await update_integration(
        integration_id=4,
        request=UpdateIntegrationRequest(name="Renamed"),
        service=IntegrationService(integrations=integrations_repository),
    )

    integrations_repository.update.assert_awaited_once_with(
        integration_id=4, data={"name": "Renamed"}
    )
    assert response.integration.id == 4


async def test_delete_integration_uses_identifier(
    integrations_repository: SimpleNamespace,
) -> None:
    await delete_integration(
        integration_id=4,
        service=IntegrationService(integrations=integrations_repository),
    )

    integrations_repository.delete.assert_awaited_once_with(integration_id=4)
