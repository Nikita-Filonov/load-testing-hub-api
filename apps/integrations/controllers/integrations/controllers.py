from apps.integrations.mappers.integrations import (
    map_integration_patch,
    map_new_integration,
)
from apps.integrations.schema.integrations.controllers import (
    CreateIntegrationRequest,
    GetIntegrationResponse,
    GetIntegrationsQuery,
    GetIntegrationsResponse,
    GetShortIntegrationsResponse,
    Integration,
    ShortIntegration,
    UpdateIntegrationRequest,
)
from services.integrations.service import IntegrationService


async def get_integration(
    integration_id: int, service: IntegrationService
) -> GetIntegrationResponse:
    integration = await service.get(integration_id=integration_id)

    return GetIntegrationResponse(integration=Integration.model_validate(integration))


async def get_integrations(
    query: GetIntegrationsQuery, service: IntegrationService
) -> GetIntegrationsResponse:
    integrations = await service.list(service_id=query.service_id)

    return GetIntegrationsResponse(
        integrations=[
            Integration.model_validate(integration) for integration in integrations
        ]
    )


async def get_short_integrations(
    query: GetIntegrationsQuery, service: IntegrationService
) -> GetShortIntegrationsResponse:
    integrations = await service.list(service_id=query.service_id)

    return GetShortIntegrationsResponse(
        integrations=[
            ShortIntegration.model_validate(integration) for integration in integrations
        ]
    )


async def create_integration(
    request: CreateIntegrationRequest, service: IntegrationService
) -> GetIntegrationResponse:
    integration = await service.create(fields=map_new_integration(request))

    return GetIntegrationResponse(integration=Integration.model_validate(integration))


async def update_integration(
    integration_id: int, request: UpdateIntegrationRequest, service: IntegrationService
):
    integration = await service.update(
        integration_id=integration_id,
        fields=map_integration_patch(request),
    )

    return GetIntegrationResponse(integration=Integration.model_validate(integration))


async def delete_integration(integration_id: int, service: IntegrationService):
    await service.delete(integration_id=integration_id)
