from collections.abc import Sequence

from core.catalog.fields import NewScenario, ScenarioPatch
from infrastructure.postgres.models import ScenariosModel
from infrastructure.postgres.repositories.load_test_results import (
    LoadTestResultsRepository,
)
from infrastructure.postgres.repositories.method_results import MethodResultsRepository
from infrastructure.postgres.repositories.scenario_settings import (
    ScenarioSettingsRepository,
)
from infrastructure.postgres.repositories.scenarios import ScenariosRepository


class ScenarioService:
    def __init__(
        self,
        *,
        scenarios: ScenariosRepository,
        settings: ScenarioSettingsRepository,
        method_results: MethodResultsRepository,
        load_test_results: LoadTestResultsRepository,
    ):
        self._scenarios = scenarios
        self._settings = settings
        self._method_results = method_results
        self._load_test_results = load_test_results

    async def get(self, scenario_id: int) -> ScenariosModel | None:
        return await self._scenarios.get_by_id(scenario_id=scenario_id)

    async def list(self, service_id: int) -> Sequence[ScenariosModel]:
        return await self._scenarios.filter(service_id=service_id)

    async def create(self, fields: NewScenario) -> ScenariosModel:
        scenario = await self._scenarios.create(data=fields)
        await self._settings.get_or_create(scenario_id=scenario.id)
        return scenario

    async def update(
        self, scenario_id: int, fields: ScenarioPatch
    ) -> ScenariosModel | None:
        return await self._scenarios.update(scenario_id=scenario_id, data=fields)

    async def delete(self, scenario_id: int) -> None:
        await self._scenarios.delete(scenario_id=scenario_id)
        await self._method_results.delete(scenario_id=scenario_id)
        await self._load_test_results.delete(scenario_id=scenario_id)
