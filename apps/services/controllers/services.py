from apps.services.schema.services import (
    CreateServiceRequest,
    GetServiceDetailsResponse,
    GetServiceResponse,
    GetServicesResponse,
    Service,
    ServiceDetails,
    UpdateServiceRequest,
)
from services.catalog.load_test_services import LoadTestServiceCatalog


async def get_service(
    service_id: int, service: LoadTestServiceCatalog
) -> GetServiceResponse:
    record = await service.get(service_id=service_id)
    return GetServiceResponse(service=Service.model_validate(record))


async def get_service_details(
    service_id: int, service: LoadTestServiceCatalog
) -> GetServiceDetailsResponse:
    record = await service.get(service_id=service_id)
    return GetServiceDetailsResponse(details=ServiceDetails.model_validate(record))


async def create_service(
    request: CreateServiceRequest, service: LoadTestServiceCatalog
) -> GetServiceDetailsResponse:
    record = await service.create(fields=request.model_dump(mode="json"))
    return GetServiceDetailsResponse(details=ServiceDetails.model_validate(record))


async def update_service(
    service_id: int,
    request: UpdateServiceRequest,
    service: LoadTestServiceCatalog,
) -> GetServiceDetailsResponse:
    record = await service.update(
        service_id=service_id,
        fields=request.model_dump(mode="json", exclude_unset=True),
    )
    return GetServiceDetailsResponse(details=ServiceDetails.model_validate(record))


async def delete_service(service_id: int, service: LoadTestServiceCatalog) -> None:
    await service.delete(service_id=service_id)


async def get_services(service: LoadTestServiceCatalog) -> GetServicesResponse:
    records = await service.list()
    return GetServicesResponse(
        services=[Service.model_validate(record) for record in records]
    )
