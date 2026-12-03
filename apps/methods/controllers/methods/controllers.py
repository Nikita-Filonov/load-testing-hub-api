from apps.methods.mappers.methods import map_method, map_method_details
from apps.methods.schema.methods.schema import (
    GetMethodDetailsQuery,
    GetMethodDetailsResponse,
    GetMethodsQuery,
    GetMethodsResponse,
    GetShortMethodsQuery,
    GetShortMethodsResponse,
    ShortMethod,
)
from apps.shared.analytics import to_analytics_period
from services.analytics.methods import MethodAnalyticsService


async def get_methods(
    query: GetMethodsQuery, service: MethodAnalyticsService
) -> GetMethodsResponse:
    period = to_analytics_period(query)
    averages = await service.list_averages(
        period=period, method=query.method, protocol=query.protocol
    )

    return GetMethodsResponse(
        methods=[map_method(result, average) for result, average in averages.items()]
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
    period = to_analytics_period(query)
    averages = await service.get_average(
        period=period, method=query.method, protocol=query.protocol
    )

    return GetMethodDetailsResponse(
        details=map_method_details(
            method=query.method, protocol=query.protocol, averages=averages
        )
    )
