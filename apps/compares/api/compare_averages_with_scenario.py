from typing import Annotated

from fastapi import APIRouter, Depends

from apps.compares.controllers.compares.compare_averages_with_scenario import (
    get_compare_averages_with_scenario,
)
from apps.compares.schema.compares.compare_averages_with_scenario import (
    GetCompareAveragesWithScenarioQuery,
    GetCompareAveragesWithScenarioResponse,
)
from apps.routes import APIRoutes
from services.comparisons.dependencies import ScenarioComparisonServiceDependency

compare_averages_with_scenario_router = APIRouter(
    prefix=APIRoutes.COMPARES, tags=[APIRoutes.COMPARES.as_tag()]
)


@compare_averages_with_scenario_router.get(
    "/compare-averages-with-scenario",
    response_model=GetCompareAveragesWithScenarioResponse,
)
async def get_compare_averages_with_scenario_view(
    query: Annotated[
        GetCompareAveragesWithScenarioQuery,
        Depends(GetCompareAveragesWithScenarioQuery.as_query),
    ],
    service: ScenarioComparisonServiceDependency,
):
    return await get_compare_averages_with_scenario(query=query, service=service)
