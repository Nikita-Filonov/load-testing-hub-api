from types import SimpleNamespace

from apps.services.controllers.services import (
    create_service,
    delete_service,
    update_service,
)
from apps.services.schema.services import CreateServiceRequest, UpdateServiceRequest
from services.catalog.load_test_services import LoadTestServiceCatalog


async def test_create_service_passes_validated_fields_to_repository(
    load_test_service_catalog: LoadTestServiceCatalog,
    services_repository: SimpleNamespace,
) -> None:
    request = CreateServiceRequest(
        url="https://service.example.com",
        name="Example service",
        cluster="production",
        namespace="load-tests",
    )

    response = await create_service(request=request, service=load_test_service_catalog)

    services_repository.create.assert_awaited_once_with(
        data={
            "url": "https://service.example.com/",
            "name": "Example service",
            "cluster": "production",
            "namespace": "load-tests",
        }
    )
    assert response.details.id == 7
    assert response.details.number_of_load_test_results == 5


async def test_update_service_sends_only_provided_fields(
    load_test_service_catalog: LoadTestServiceCatalog,
    services_repository: SimpleNamespace,
) -> None:
    response = await update_service(
        service_id=7,
        request=UpdateServiceRequest(name="New name"),
        service=load_test_service_catalog,
    )

    services_repository.update.assert_awaited_once_with(
        service_id=7, data={"name": "New name"}
    )
    assert response.details.id == 7


async def test_delete_service_clears_related_records(
    load_test_service_catalog: LoadTestServiceCatalog,
    services_repository: SimpleNamespace,
    scenarios_repository: SimpleNamespace,
    integrations_repository: SimpleNamespace,
    method_results_repository: SimpleNamespace,
    load_test_results_repository: SimpleNamespace,
) -> None:
    await delete_service(service_id=7, service=load_test_service_catalog)

    services_repository.delete.assert_awaited_once_with(service_id=7)
    for repository in (
        scenarios_repository,
        integrations_repository,
        method_results_repository,
        load_test_results_repository,
    ):
        repository.delete.assert_awaited_once_with(service_id=7)
