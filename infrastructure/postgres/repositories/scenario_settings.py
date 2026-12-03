from sqlalchemy import update

from core.catalog.scenario_settings import ScenarioSettingsPatch
from infrastructure.postgres.client import PostgresSession
from infrastructure.postgres.models import ScenarioSettingsModel
from infrastructure.postgres.repositories.settings import SettingsRepository


class ScenarioSettingsRepository(SettingsRepository[ScenarioSettingsModel]):
    model = ScenarioSettingsModel

    async def get_or_create(self, scenario_id: int) -> ScenarioSettingsModel:
        return await self.get_or_create_by_primary_key(scenario_id=scenario_id)

    async def update(
        self, scenario_id: int, data: ScenarioSettingsPatch
    ) -> ScenarioSettingsModel:
        statement = (
            update(self.model)
            .where(self.model.scenario_id == scenario_id)
            .values(**data)
            .returning(self.model)
        )
        return (await self.session.execute(statement)).scalar_one()


async def get_scenario_settings_repository(
    session: PostgresSession,
) -> ScenarioSettingsRepository:
    return ScenarioSettingsRepository(session=session)
