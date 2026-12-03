from fastapi import APIRouter

from apps.routes import APIRoutes
from apps.services.controllers.services import (
    create_service,
    delete_service,
    get_service,
    get_service_details,
    get_services,
    update_service,
)
from apps.services.schema.services import (
    CreateServiceRequest,
    GetServiceDetailsResponse,
    GetServiceResponse,
    GetServicesResponse,
    UpdateServiceRequest,
)
from services.catalog.dependencies import LoadTestServiceCatalogDependency

services_router = APIRouter(
    prefix=APIRoutes.SERVICES, tags=[APIRoutes.SERVICES.as_tag()]
)


@services_router.get("/{service_id}", response_model=GetServiceResponse)
async def get_service_view(
    service_id: int,
    service: LoadTestServiceCatalogDependency,
):
    return await get_service(service_id=service_id, service=service)


@services_router.get("/details/{service_id}", response_model=GetServiceDetailsResponse)
async def get_service_details_view(
    service_id: int,
    service: LoadTestServiceCatalogDependency,
):
    return await get_service_details(service_id=service_id, service=service)


@services_router.get("", response_model=GetServicesResponse)
async def get_services_view(
    service: LoadTestServiceCatalogDependency,
):
    return await get_services(service=service)


@services_router.post("", response_model=GetServiceDetailsResponse)
async def create_service_view(
    request: CreateServiceRequest,
    service: LoadTestServiceCatalogDependency,
):
    return await create_service(request=request, service=service)


@services_router.patch("/{service_id}", response_model=GetServiceDetailsResponse)
async def update_service_view(
    service_id: int,
    request: UpdateServiceRequest,
    service: LoadTestServiceCatalogDependency,
):
    return await update_service(service_id=service_id, request=request, service=service)


@services_router.delete("/{service_id}")
async def delete_service_view(
    service_id: int,
    service: LoadTestServiceCatalogDependency,
):
    return await delete_service(service_id=service_id, service=service)
