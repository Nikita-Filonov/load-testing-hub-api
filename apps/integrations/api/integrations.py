from typing import Annotated

from fastapi import APIRouter, Depends

from apps.integrations.controllers.integrations.builders import build_integration_url
from apps.integrations.controllers.integrations.controllers import (
    create_integration,
    delete_integration,
    get_integration,
    get_integrations,
    get_short_integrations,
    update_integration,
)
from apps.integrations.schema.integrations.builders import (
    BuildIntegrationURLRequest,
    BuildIntegrationURLResponse,
)
from apps.integrations.schema.integrations.controllers import (
    CreateIntegrationRequest,
    GetIntegrationResponse,
    GetIntegrationsQuery,
    GetIntegrationsResponse,
    GetShortIntegrationsResponse,
    UpdateIntegrationRequest,
)
from apps.routes import APIRoutes
from services.integrations.dependencies import (
    IntegrationServiceDependency,
    IntegrationURLServiceDependency,
)

integrations_router = APIRouter(
    prefix=APIRoutes.INTEGRATIONS, tags=[APIRoutes.INTEGRATIONS.as_tag()]
)


@integrations_router.get("", response_model=GetIntegrationsResponse)
async def get_integrations_view(
    query: Annotated[GetIntegrationsQuery, Depends(GetIntegrationsQuery.as_query)],
    service: IntegrationServiceDependency,
):
    return await get_integrations(query=query, service=service)


@integrations_router.get("/short", response_model=GetShortIntegrationsResponse)
async def get_short_integrations_view(
    query: Annotated[GetIntegrationsQuery, Depends(GetIntegrationsQuery.as_query)],
    service: IntegrationServiceDependency,
):
    return await get_short_integrations(query=query, service=service)


@integrations_router.get("/{integration_id}", response_model=GetIntegrationResponse)
async def get_integration_view(
    integration_id: int,
    service: IntegrationServiceDependency,
):
    return await get_integration(integration_id=integration_id, service=service)


@integrations_router.post("", response_model=GetIntegrationResponse)
async def create_integration_view(
    request: CreateIntegrationRequest,
    service: IntegrationServiceDependency,
):
    return await create_integration(request=request, service=service)


@integrations_router.patch("/{integration_id}", response_model=GetIntegrationResponse)
async def update_integration_view(
    integration_id: int,
    request: UpdateIntegrationRequest,
    service: IntegrationServiceDependency,
):
    return await update_integration(
        integration_id=integration_id, request=request, service=service
    )


@integrations_router.delete("/{integration_id}")
async def delete_integration_view(
    integration_id: int,
    service: IntegrationServiceDependency,
):
    return await delete_integration(integration_id=integration_id, service=service)


@integrations_router.post(
    "/build-integration-url", response_model=BuildIntegrationURLResponse
)
async def build_integration_url_view(
    request: BuildIntegrationURLRequest,
    service: IntegrationURLServiceDependency,
):
    return await build_integration_url(request=request, service=service)
