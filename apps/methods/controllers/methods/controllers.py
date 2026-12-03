from apps.methods.schema.methods.schema import (
    GetMethodDetailsQuery,
    GetMethodDetailsResponse,
    GetMethodsQuery,
    GetMethodsResponse,
    GetShortMethodsQuery,
    GetShortMethodsResponse,
    Method,
    MethodDetails,
    ShortMethod,
)
from services.analytics.methods import MethodAnalyticsService
from services.analytics.scope import AnalyticsPeriod


async def get_methods(
    query: GetMethodsQuery, service: MethodAnalyticsService
) -> GetMethodsResponse:
    period = AnalyticsPeriod(**query.model_dump(exclude={"method", "protocol"}))
    averages = await service.list_averages(
        period=period, method=query.method, protocol=query.protocol
    )

    return GetMethodsResponse(
        methods=[
            Method(
                method=result.method,
                protocol=result.protocol,
                min_response_time=average.min_response_time,
                max_response_time=average.max_response_time,
                number_of_requests=average.number_of_requests,
                number_of_failures=average.number_of_failures,
                requests_per_second=average.requests_per_second,
                failures_per_second=average.failures_per_second,
                median_response_time=average.median_response_time,
                average_response_time=average.average_response_time,
            )
            for result, average in averages.items()
        ]
    )


async def get_short_methods(
    query: GetShortMethodsQuery, service: MethodAnalyticsService
) -> GetShortMethodsResponse:
    results = await service.list_short(
        service_id=query.service_id, scenario_id=query.scenario_id
    )

    return GetShortMethodsResponse(
        methods=[ShortMethod.model_validate(result) for result in results]
    )


async def get_method_details(
    query: GetMethodDetailsQuery, service: MethodAnalyticsService
) -> GetMethodDetailsResponse:
    period = AnalyticsPeriod(**query.model_dump(exclude={"method", "protocol"}))
    averages = await service.get_average(
        period=period, method=query.method, protocol=query.protocol
    )

    return GetMethodDetailsResponse(
        details=MethodDetails(
            method=query.method,
            protocol=query.protocol,
            max_response_time=averages.max_response_time,
            min_response_time=averages.min_response_time,
            number_of_requests=averages.number_of_requests,
            number_of_failures=averages.number_of_failures,
            requests_per_second=averages.requests_per_second,
            failures_per_second=averages.failures_per_second,
            median_response_time=averages.median_response_time,
            average_response_time=averages.average_response_time,
            average_content_length=averages.average_content_length,
            response_time_percentile_50=averages.response_time_percentile_50,
            response_time_percentile_60=averages.response_time_percentile_60,
            response_time_percentile_70=averages.response_time_percentile_70,
            response_time_percentile_80=averages.response_time_percentile_80,
            response_time_percentile_90=averages.response_time_percentile_90,
            response_time_percentile_95=averages.response_time_percentile_95,
            response_time_percentile_99=averages.response_time_percentile_99,
            response_time_percentile_100=averages.response_time_percentile_100,
        )
    )
