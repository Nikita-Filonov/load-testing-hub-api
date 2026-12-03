from apps.analytics.mappers.averages import map_run_averages
from apps.analytics.schema.average_analytics import (
    GetAverageAnalyticsResponse,
)
from apps.analytics.schema.results_analytics import GetResultsAnalyticsQuery
from apps.shared.analytics import to_analytics_period
from services.analytics.results import RunAnalyticsService


async def get_average_analytics(
    query: GetResultsAnalyticsQuery, service: RunAnalyticsService
) -> GetAverageAnalyticsResponse:
    averages = await service.get_average(period=to_analytics_period(query))

    return GetAverageAnalyticsResponse(analytics=map_run_averages(averages))
