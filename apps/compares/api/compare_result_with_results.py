from typing import Annotated

from fastapi import APIRouter, Depends

from apps.compares.controllers.compares.compare_result_with_results.compares import (
    get_compare_result_with_results,
)
from apps.compares.schema.compares.compare_result_with_results import (
    GetCompareResultWithResultsQuery,
    GetCompareResultWithResultsResponse,
)
from apps.routes import APIRoutes
from services.comparisons.dependencies import RunComparisonServiceDependency

compare_result_with_results_router = APIRouter(
    prefix=APIRoutes.COMPARES, tags=[APIRoutes.COMPARES.as_tag()]
)


@compare_result_with_results_router.get(
    "/compare-result-with-results", response_model=GetCompareResultWithResultsResponse
)
async def get_compare_result_with_results_view(
    query: Annotated[
        GetCompareResultWithResultsQuery,
        Depends(GetCompareResultWithResultsQuery.as_query),
    ],
    service: RunComparisonServiceDependency,
):
    return await get_compare_result_with_results(query=query, service=service)
