from collections.abc import Sequence

from core.integrations import IntegrationPatch, NewIntegration
from infrastructure.postgres.models import IntegrationsModel
from infrastructure.postgres.repositories.integrations import IntegrationsRepository


class IntegrationService:
    def __init__(self, integrations: IntegrationsRepository):
        self._integrations = integrations

    async def get(self, integration_id: int) -> IntegrationsModel:
        return await self._integrations.get_by_id(integration_id=integration_id)

    async def list(self, service_id: int) -> Sequence[IntegrationsModel]:
        return await self._integrations.filter(service_id=service_id)

    async def create(self, fields: NewIntegration) -> IntegrationsModel:
        return await self._integrations.create(data=fields)

    async def update(
        self, integration_id: int, fields: IntegrationPatch
    ) -> IntegrationsModel | None:
        return await self._integrations.update(
            integration_id=integration_id, data=fields
        )

    async def delete(self, integration_id: int) -> None:
        await self._integrations.delete(integration_id=integration_id)
