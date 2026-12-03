from fastapi import APIRouter

from apps.routes import APIRoutes
from apps.services.controllers.scenario_settings import (
    get_scenario_settings,
    update_scenario_settings,
)
from apps.services.schema.scenario_settings import (
    GetScenarioSettingsResponse,
    UpdateScenarioSettingsRequest,
)
from services.catalog.dependencies import ScenarioSettingsServiceDependency

scenario_settings_router = APIRouter(
    prefix=APIRoutes.SCENARIO_SETTINGS, tags=[APIRoutes.SCENARIO_SETTINGS.as_tag()]
)


@scenario_settings_router.get(
    "/{scenario_id}", response_model=GetScenarioSettingsResponse
)
async def get_scenario_settings_view(
    scenario_id: int,
    service: ScenarioSettingsServiceDependency,
):
    return await get_scenario_settings(scenario_id=scenario_id, service=service)


@scenario_settings_router.patch(
    "/{scenario_id}", response_model=GetScenarioSettingsResponse
)
async def update_scenario_settings_view(
    scenario_id: int,
    request: UpdateScenarioSettingsRequest,
    service: ScenarioSettingsServiceDependency,
):
    return await update_scenario_settings(
        scenario_id=scenario_id, request=request, service=service
    )
