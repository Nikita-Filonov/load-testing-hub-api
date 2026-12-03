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
from apps.methods.schema.methods.analytics import GetMethodDetailsAnalyticsQuery
from services.analytics.methods import MethodAnalyticsService
from services.analytics.scope import AnalyticsPeriod


async def get_method_details_percentiles_analytics(
    query: GetMethodDetailsAnalyticsQuery,
    service: MethodAnalyticsService,
) -> GetPercentilesAnalyticsResponse:
    period = AnalyticsPeriod(**query.model_dump(exclude={"method", "protocol"}))
    results = await service.list_series(
        period=period, method=query.method, protocol=query.protocol
    )
    return build_percentiles_analytics(results=results)


async def get_method_details_number_of_requests_analytics(
    query: GetMethodDetailsAnalyticsQuery,
    service: MethodAnalyticsService,
) -> GetNumberOfRequestsAnalyticsResponse:
    period = AnalyticsPeriod(**query.model_dump(exclude={"method", "protocol"}))
    results = await service.list_series(
        period=period, method=query.method, protocol=query.protocol
    )
    return build_number_of_requests_analytics(results=results)


async def get_method_details_requests_per_second_analytics(
    query: GetMethodDetailsAnalyticsQuery,
    service: MethodAnalyticsService,
) -> GetRequestsPerSecondAnalyticsResponse:
    period = AnalyticsPeriod(**query.model_dump(exclude={"method", "protocol"}))
    results = await service.list_series(
        period=period, method=query.method, protocol=query.protocol
    )
    return build_requests_per_second_analytics(results=results)


async def get_method_details_response_times_analytics(
    query: GetMethodDetailsAnalyticsQuery,
    service: MethodAnalyticsService,
) -> GetResponseTimesAnalyticsResponse:
    period = AnalyticsPeriod(**query.model_dump(exclude={"method", "protocol"}))
    results = await service.list_series(
        period=period, method=query.method, protocol=query.protocol
    )
    return build_response_times_analytics(results=results)
