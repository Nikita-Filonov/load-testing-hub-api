from sqlalchemy import update

from core.comparisons.fields import CompareSettingsPatch
from infrastructure.postgres.client import PostgresSession
from infrastructure.postgres.models import CompareSettingsModel
from infrastructure.postgres.repositories.settings import SettingsRepository


class CompareSettingsRepository(SettingsRepository[CompareSettingsModel]):
    model = CompareSettingsModel

    async def get_or_create(self, service_id: int) -> CompareSettingsModel:
        return await self.get_or_create_by_primary_key(service_id=service_id)

    async def update(
        self, service_id: int, data: CompareSettingsPatch
    ) -> CompareSettingsModel:
        statement = (
            update(self.model)
            .where(self.model.service_id == service_id)
            .values(**data)
            .returning(self.model)
        )
        return (await self.session.execute(statement)).scalar_one()


async def get_compare_settings_repository(
    session: PostgresSession,
) -> CompareSettingsRepository:
    return CompareSettingsRepository(session=session)
