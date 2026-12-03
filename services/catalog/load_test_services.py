from collections.abc import Sequence

from core.catalog.fields import NewService, ServicePatch
from infrastructure.postgres.models import ServicesModel
from infrastructure.postgres.repositories.integrations import IntegrationsRepository
from infrastructure.postgres.repositories.load_test_results import (
    LoadTestResultsRepository,
)
from infrastructure.postgres.repositories.method_results import MethodResultsRepository
from infrastructure.postgres.repositories.scenarios import ScenariosRepository
from infrastructure.postgres.repositories.services import ServicesRepository


class LoadTestServiceCatalog:
    def __init__(
        self,
        *,
        services: ServicesRepository,
        scenarios: ScenariosRepository,
        integrations: IntegrationsRepository,
        method_results: MethodResultsRepository,
        load_test_results: LoadTestResultsRepository,
    ):
        self._services = services
        self._scenarios = scenarios
        self._integrations = integrations
        self._method_results = method_results
        self._load_test_results = load_test_results

    async def get(self, service_id: int) -> ServicesModel | None:
        return await self._services.get_by_id(service_id=service_id)

    async def list(self) -> Sequence[ServicesModel]:
        return await self._services.filter()

    async def create(self, fields: NewService) -> ServicesModel:
        return await self._services.create(data=fields)

    async def update(
        self, service_id: int, fields: ServicePatch
    ) -> ServicesModel | None:
        return await self._services.update(service_id=service_id, data=fields)

    async def delete(self, service_id: int) -> None:
        await self._services.delete(service_id=service_id)
        await self._scenarios.delete(service_id=service_id)
        await self._integrations.delete(service_id=service_id)
        await self._method_results.delete(service_id=service_id)
        await self._load_test_results.delete(service_id=service_id)
