from typing import Annotated

from fastapi import APIRouter, Depends

from apps.compares.controllers.compares.compare_method_with_scenario import (
    get_compare_method_with_scenario,
)
from apps.compares.schema.compares.compare_method_with_scenario import (
    GetCompareMethodWithScenarioQuery,
    GetCompareMethodWithScenarioResponse,
)
from apps.routes import APIRoutes
from services.comparisons.dependencies import ScenarioComparisonServiceDependency

compare_method_with_scenario_router = APIRouter(
    prefix=APIRoutes.COMPARES, tags=[APIRoutes.COMPARES.as_tag()]
)


@compare_method_with_scenario_router.get(
    "/compare-method-with-scenario", response_model=GetCompareMethodWithScenarioResponse
)
async def get_compare_method_with_scenario_view(
    query: Annotated[
        GetCompareMethodWithScenarioQuery,
        Depends(GetCompareMethodWithScenarioQuery.as_query),
    ],
    service: ScenarioComparisonServiceDependency,
):
    return await get_compare_method_with_scenario(query=query, service=service)
