from infrastructure.postgres.client import PostgresSession
from infrastructure.postgres.models import CompareSettingsModel
from infrastructure.postgres.orm.repository import BasePostgresRepository


class CompareSettingsRepository(BasePostgresRepository[CompareSettingsModel]):
    model = CompareSettingsModel

    async def get_or_create(self, service_id: int) -> CompareSettingsModel:
        return await self.get_or_create_by_primary_key(service_id=service_id)

    async def update(self, service_id: int, data: dict) -> CompareSettingsModel:
        return await self.model.update(
            self.session, clause_filter=(self.model.service_id == service_id,), **data
        )


async def get_compare_settings_repository(
    session: PostgresSession,
) -> CompareSettingsRepository:
    return CompareSettingsRepository(session=session)
