from typing import Annotated

from fastapi import APIRouter, Depends

from apps.analytics.controllers.average_analytics import get_average_analytics
from apps.analytics.schema.average_analytics import GetAverageAnalyticsResponse
from apps.analytics.schema.results_analytics import GetResultsAnalyticsQuery
from apps.routes import APIRoutes
from services.analytics.dependencies import RunAnalyticsServiceDependency

average_analytics_router = APIRouter(
    prefix=APIRoutes.AVERAGE_ANALYTICS, tags=[APIRoutes.AVERAGE_ANALYTICS.as_tag()]
)


@average_analytics_router.get("", response_model=GetAverageAnalyticsResponse)
async def get_average_analytics_view(
    query: Annotated[
        GetResultsAnalyticsQuery, Depends(GetResultsAnalyticsQuery.as_query)
    ],
    service: RunAnalyticsServiceDependency,
):
    return await get_average_analytics(query=query, service=service)
