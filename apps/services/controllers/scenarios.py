from apps.services.schema.scenarios import (
    CreateScenarioRequest,
    GetScenarioDetailsResponse,
    GetScenarioResponse,
    GetScenariosQuery,
    GetScenariosResponse,
    Scenario,
    ScenarioDetails,
    UpdateScenarioRequest,
)
from services.catalog.scenarios import ScenarioService


async def get_scenario(
    scenario_id: int, service: ScenarioService
) -> GetScenarioResponse:
    scenario = await service.get(scenario_id)
    return GetScenarioResponse(scenario=Scenario.model_validate(scenario))


async def get_scenarios(
    query: GetScenariosQuery, service: ScenarioService
) -> GetScenariosResponse:
    scenarios = await service.list(query.service_id)
    return GetScenariosResponse(
        scenarios=[Scenario.model_validate(scenario) for scenario in scenarios]
    )


async def create_scenario(
    request: CreateScenarioRequest, service: ScenarioService
) -> GetScenarioDetailsResponse:
    scenario = await service.create(request.model_dump(mode="json"))
    return GetScenarioDetailsResponse(details=ScenarioDetails.model_validate(scenario))


async def update_scenario(
    scenario_id: int,
    request: UpdateScenarioRequest,
    service: ScenarioService,
) -> GetScenarioDetailsResponse:
    scenario = await service.update(
        scenario_id, request.model_dump(mode="json", exclude_unset=True)
    )
    return GetScenarioDetailsResponse(details=ScenarioDetails.model_validate(scenario))


async def delete_scenario(scenario_id: int, service: ScenarioService) -> None:
    await service.delete(scenario_id)


async def get_scenario_details(
    scenario_id: int, service: ScenarioService
) -> GetScenarioDetailsResponse:
    scenario = await service.get(scenario_id)
    return GetScenarioDetailsResponse(details=ScenarioDetails.model_validate(scenario))
