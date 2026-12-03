from typing import Annotated

from fastapi import APIRouter, Depends

from apps.compares.controllers.compares.compare_result_with_averages import (
    get_compare_result_with_averages,
)
from apps.compares.schema.compares.compare_result_with_averages import (
    GetCompareResultWithAveragesQuery,
    GetCompareResultWithAveragesResponse,
)
from apps.routes import APIRoutes
from services.comparisons.dependencies import RunComparisonServiceDependency

compare_result_with_averages_router = APIRouter(
    prefix=APIRoutes.COMPARES, tags=[APIRoutes.COMPARES.as_tag()]
)


@compare_result_with_averages_router.get(
    "/compare-result-with-averages", response_model=GetCompareResultWithAveragesResponse
)
async def get_compare_result_with_averages_view(
    query: Annotated[
        GetCompareResultWithAveragesQuery,
        Depends(GetCompareResultWithAveragesQuery.as_query),
    ],
    service: RunComparisonServiceDependency,
):
    return await get_compare_result_with_averages(query=query, service=service)
