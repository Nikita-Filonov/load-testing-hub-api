from typing import Annotated

from fastapi import APIRouter, Depends

from apps.routes import APIRoutes
from apps.services.controllers.scenarios import (
    create_scenario,
    delete_scenario,
    get_scenario,
    get_scenario_details,
    get_scenarios,
    update_scenario,
)
from apps.services.schema.scenarios import (
    CreateScenarioRequest,
    GetScenarioDetailsResponse,
    GetScenarioResponse,
    GetScenariosQuery,
    GetScenariosResponse,
    UpdateScenarioRequest,
)
from services.catalog.dependencies import ScenarioServiceDependency

scenarios_router = APIRouter(
    prefix=APIRoutes.SCENARIOS, tags=[APIRoutes.SCENARIOS.as_tag()]
)


@scenarios_router.get("/{scenario_id}", response_model=GetScenarioResponse)
async def get_scenario_view(
    scenario_id: int,
    service: ScenarioServiceDependency,
):
    return await get_scenario(scenario_id=scenario_id, service=service)


@scenarios_router.get("", response_model=GetScenariosResponse)
async def get_scenarios_view(
    query: Annotated[GetScenariosQuery, Depends(GetScenariosQuery.as_query)],
    service: ScenarioServiceDependency,
):
    return await get_scenarios(query=query, service=service)


@scenarios_router.get(
    "/details/{scenario_id}", response_model=GetScenarioDetailsResponse
)
async def get_scenario_details_view(
    scenario_id: int,
    service: ScenarioServiceDependency,
):
    return await get_scenario_details(scenario_id=scenario_id, service=service)


@scenarios_router.post("", response_model=GetScenarioDetailsResponse)
async def create_scenario_view(
    request: CreateScenarioRequest,
    service: ScenarioServiceDependency,
):
    return await create_scenario(request=request, service=service)


@scenarios_router.patch("/{scenario_id}", response_model=GetScenarioDetailsResponse)
async def update_scenario_view(
    scenario_id: int,
    request: UpdateScenarioRequest,
    service: ScenarioServiceDependency,
):
    return await update_scenario(
        scenario_id=scenario_id, request=request, service=service
    )


@scenarios_router.delete("/{scenario_id}")
async def delete_scenario_view(
    scenario_id: int,
    service: ScenarioServiceDependency,
):
    return await delete_scenario(scenario_id=scenario_id, service=service)
