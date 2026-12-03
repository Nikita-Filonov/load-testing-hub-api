from apps.analytics.controllers.series import (
    build_number_of_requests_analytics,
    build_percentiles_analytics,
    build_requests_per_second_analytics,
    build_response_times_analytics,
)
from apps.analytics.schema.analytics.number_of_requests_analytics import (
    GetNumberOfRequestsAnalyticsResponse,
)
from apps.analytics.schema.analytics.percentiles_analytics import (
    GetPercentilesAnalyticsResponse,
)
from apps.analytics.schema.analytics.requests_per_second_analytics import (
    GetRequestsPerSecondAnalyticsResponse,
)
from apps.analytics.schema.analytics.response_times_analytics import (
    GetResponseTimesAnalyticsResponse,
)
from apps.analytics.schema.results_analytics import GetResultsAnalyticsQuery
from apps.shared.analytics import to_analytics_period
from services.analytics.results import RunAnalyticsService


async def get_results_percentiles_analytics(
    query: GetResultsAnalyticsQuery,
    service: RunAnalyticsService,
) -> GetPercentilesAnalyticsResponse:
    results = await service.list(period=to_analytics_period(query))
    return build_percentiles_analytics(results=results)


async def get_results_number_of_requests_analytics(
    query: GetResultsAnalyticsQuery,
    service: RunAnalyticsService,
) -> GetNumberOfRequestsAnalyticsResponse:
    results = await service.list(period=to_analytics_period(query))
    return build_number_of_requests_analytics(results=results)


async def get_results_requests_per_second_analytics(
    query: GetResultsAnalyticsQuery,
    service: RunAnalyticsService,
) -> GetRequestsPerSecondAnalyticsResponse:
    results = await service.list(period=to_analytics_period(query))
    return build_requests_per_second_analytics(results=results)


async def get_results_response_times_analytics(
    query: GetResultsAnalyticsQuery,
    service: RunAnalyticsService,
) -> GetResponseTimesAnalyticsResponse:
    results = await service.list(period=to_analytics_period(query))
    return build_response_times_analytics(results=results)
