from apps.analytics.schema.methods_analytics import (
    GetMethodsAnalyticsQuery,
    GetMethodsNumberOfRequestsAnalyticsResponse,
    GetMethodsRequestsPerSecondAnalyticsResponse,
    GetMethodsResponseTimesAnalyticsResponse,
    MethodsNumberOfRequestsAnalytics,
    MethodsRequestsPerSecondAnalytics,
    MethodsResponseTimesAnalytics,
)
from services.analytics.methods import MethodAnalyticsService
from services.analytics.scope import AnalyticsPeriod


async def get_methods_number_of_requests_analytics(
    query: GetMethodsAnalyticsQuery, service: MethodAnalyticsService
) -> GetMethodsNumberOfRequestsAnalyticsResponse:
    averages = await service.list_averages(period=AnalyticsPeriod(**query.model_dump()))

    return GetMethodsNumberOfRequestsAnalyticsResponse(
        analytics=[
            MethodsNumberOfRequestsAnalytics(
                method=result.method,
                protocol=result.protocol,
                number_of_requests=average.number_of_requests,
                number_of_failures=average.number_of_failures,
            )
            for result, average in averages.items()
        ]
    )


async def get_methods_requests_per_second_analytics(
    query: GetMethodsAnalyticsQuery, service: MethodAnalyticsService
) -> GetMethodsRequestsPerSecondAnalyticsResponse:
    averages = await service.list_averages(period=AnalyticsPeriod(**query.model_dump()))

    return GetMethodsRequestsPerSecondAnalyticsResponse(
        analytics=[
            MethodsRequestsPerSecondAnalytics(
                method=result.method,
                protocol=result.protocol,
                requests_per_second=average.requests_per_second,
                failures_per_second=average.failures_per_second,
            )
            for result, average in averages.items()
        ]
    )


async def get_methods_response_times_analytics(
    query: GetMethodsAnalyticsQuery, service: MethodAnalyticsService
) -> GetMethodsResponseTimesAnalyticsResponse:
    averages = await service.list_averages(period=AnalyticsPeriod(**query.model_dump()))

    return GetMethodsResponseTimesAnalyticsResponse(
        analytics=[
            MethodsResponseTimesAnalytics(
                method=result.method,
                protocol=result.protocol,
                max_response_time=average.max_response_time,
                min_response_time=average.min_response_time,
                median_response_time=average.median_response_time,
                average_response_time=average.average_response_time,
            )
            for result, average in averages.items()
        ]
    )
