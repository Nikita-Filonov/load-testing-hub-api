from core.catalog.scenario_settings import ScenarioSettingsPatch
from infrastructure.postgres.models import ScenarioSettingsModel
from infrastructure.postgres.repositories.scenario_settings import (
    ScenarioSettingsRepository,
)


class ScenarioSettingsService:
    def __init__(self, settings: ScenarioSettingsRepository):
        self._settings = settings

    async def get(self, scenario_id: int) -> ScenarioSettingsModel:
        return await self._settings.get_or_create(scenario_id=scenario_id)

    async def update(
        self, scenario_id: int, fields: ScenarioSettingsPatch
    ) -> ScenarioSettingsModel:
        return await self._settings.update(scenario_id=scenario_id, data=fields)
