from apps.analytics.mappers.methods import (
    map_method_request_counts,
    map_method_requests_per_second,
    map_method_response_times,
)
from apps.analytics.schema.methods_analytics import (
    GetMethodsAnalyticsQuery,
    GetMethodsNumberOfRequestsAnalyticsResponse,
    GetMethodsRequestsPerSecondAnalyticsResponse,
    GetMethodsResponseTimesAnalyticsResponse,
)
from apps.shared.analytics import to_analytics_period
from services.analytics.methods import MethodAnalyticsService


async def get_methods_number_of_requests_analytics(
    query: GetMethodsAnalyticsQuery, service: MethodAnalyticsService
) -> GetMethodsNumberOfRequestsAnalyticsResponse:
    averages = await service.list_averages(period=to_analytics_period(query))

    return GetMethodsNumberOfRequestsAnalyticsResponse(
        analytics=[
            map_method_request_counts(result, average)
            for result, average in averages.items()
        ]
    )


async def get_methods_requests_per_second_analytics(
    query: GetMethodsAnalyticsQuery, service: MethodAnalyticsService
) -> GetMethodsRequestsPerSecondAnalyticsResponse:
    averages = await service.list_averages(period=to_analytics_period(query))

    return GetMethodsRequestsPerSecondAnalyticsResponse(
        analytics=[
            map_method_requests_per_second(result, average)
            for result, average in averages.items()
        ]
    )


async def get_methods_response_times_analytics(
    query: GetMethodsAnalyticsQuery, service: MethodAnalyticsService
) -> GetMethodsResponseTimesAnalyticsResponse:
    averages = await service.list_averages(period=to_analytics_period(query))

    return GetMethodsResponseTimesAnalyticsResponse(
        analytics=[
            map_method_response_times(result, average)
            for result, average in averages.items()
        ]
    )
