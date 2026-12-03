from typing import Annotated

from fastapi import APIRouter, Depends

from apps.compares.controllers.compares.compare_result_with_scenario import (
    get_compare_result_with_scenario,
)
from apps.compares.schema.compares.compare_result_with_scenario import (
    GetCompareResultWithScenarioQuery,
    GetCompareResultWithScenarioResponse,
)
from apps.routes import APIRoutes
from services.comparisons.dependencies import ScenarioComparisonServiceDependency

compare_result_with_scenario_router = APIRouter(
    prefix=APIRoutes.COMPARES, tags=[APIRoutes.COMPARES.as_tag()]
)


@compare_result_with_scenario_router.get(
    "/compare-result-with-scenario", response_model=GetCompareResultWithScenarioResponse
)
async def get_compare_result_with_scenario_view(
    query: Annotated[
        GetCompareResultWithScenarioQuery,
        Depends(GetCompareResultWithScenarioQuery.as_query),
    ],
    service: ScenarioComparisonServiceDependency,
):
    return await get_compare_result_with_scenario(query=query, service=service)
