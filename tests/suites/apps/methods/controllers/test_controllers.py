from collections.abc import Callable
from types import SimpleNamespace

from apps.methods.controllers.methods.controllers import (
    get_method_details,
    get_methods,
    get_short_methods,
)
from apps.methods.schema.methods.schema import (
    GetMethodDetailsQuery,
    GetMethodsQuery,
    GetShortMethodsQuery,
)
from services.analytics.methods import MethodAnalyticsService
from tests.fixtures.domain import END, START, Record
from tools.protocols import ProtocolType


async def test_methods_list_combines_distinct_methods_with_averages(
    record_factory: Callable[..., Record],
    method_result_record: Record,
    method_results_repository: SimpleNamespace,
) -> None:
    method_results_repository.filter_with_distinct_by_method.return_value = [
        method_result_record
    ]
    method_results_repository.get_averages_for_method_results.return_value = {
        method_result_record: record_factory(
            number_of_requests=1234, average_response_time=75
        )
    }
    query = GetMethodsQuery(
        method="GET /api/tests",
        protocol=ProtocolType.HTTP,
        serviceId=7,
        scenarioId=12,
        startDatetime=START,
        endDatetime=END,
    )

    response = await get_methods(
        query=query, service=MethodAnalyticsService(results=method_results_repository)
    )

    method_results_repository.filter_with_distinct_by_method.assert_awaited_once_with(
        method="GET /api/tests",
        protocol=ProtocolType.HTTP,
        service_id=7,
        scenario_id=12,
    )
    method_results_repository.get_averages_for_method_results.assert_awaited_once_with(
        results=[method_result_record],
        service_id=7,
        scenario_id=12,
        start_datetime=START,
        end_datetime=END,
    )
    assert response.methods[0].number_of_requests == 1234
    assert response.methods[0].average_response_time == 75


async def test_short_methods_return_distinct_identifiers(
    method_result_record: Record,
    method_results_repository: SimpleNamespace,
) -> None:
    method_results_repository.filter_with_distinct_by_method.return_value = [
        method_result_record
    ]

    response = await get_short_methods(
        query=GetShortMethodsQuery(serviceId=7, scenarioId=12),
        service=MethodAnalyticsService(results=method_results_repository),
    )

    method_results_repository.filter_with_distinct_by_method.assert_awaited_once_with(
        service_id=7, scenario_id=12, include_protocol_variants=False
    )
    assert [(item.method, item.protocol) for item in response.methods] == [
        ("GET /api/tests", ProtocolType.HTTP)
    ]


async def test_method_details_include_average_and_percentile(
    record_factory: Callable[..., Record],
    method_results_repository: SimpleNamespace,
) -> None:
    method_results_repository.get_averages.return_value = record_factory(
        number_of_requests=1234,
        average_content_length=768,
        response_time_percentile_95=140,
    )
    query = GetMethodDetailsQuery(
        method="GET /api/tests",
        protocol=ProtocolType.HTTP,
        serviceId=7,
        scenarioId=12,
        startDatetime=START,
        endDatetime=END,
    )

    response = await get_method_details(
        query=query, service=MethodAnalyticsService(results=method_results_repository)
    )

    assert response.details.protocol == ProtocolType.HTTP
    method_results_repository.get_averages.assert_awaited_once_with(
        **query.model_dump()
    )
    assert response.details.number_of_requests == 1234
    assert response.details.average_content_length == 768
    assert response.details.response_time_percentile_95 == 140
