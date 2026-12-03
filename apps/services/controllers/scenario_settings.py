from apps.services.mappers.scenario_settings import map_scenario_settings_patch
from apps.services.schema.scenario_settings import (
    GetScenarioSettingsResponse,
    ScenarioSettings,
    UpdateScenarioSettingsRequest,
)
from services.catalog.scenario_settings import ScenarioSettingsService


async def get_scenario_settings(
    scenario_id: int, service: ScenarioSettingsService
) -> GetScenarioSettingsResponse:
    settings = await service.get(scenario_id=scenario_id)
    return GetScenarioSettingsResponse(
        settings=ScenarioSettings.model_validate(settings)
    )


async def update_scenario_settings(
    scenario_id: int,
    request: UpdateScenarioSettingsRequest,
    service: ScenarioSettingsService,
) -> GetScenarioSettingsResponse:
    settings = await service.update(
        scenario_id=scenario_id, fields=map_scenario_settings_patch(request)
    )
    return GetScenarioSettingsResponse(
        settings=ScenarioSettings.model_validate(settings)
    )
