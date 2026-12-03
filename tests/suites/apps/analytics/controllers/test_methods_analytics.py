from collections.abc import Callable
from types import SimpleNamespace

import pytest

from apps.analytics.controllers.methods_analytics import (
    get_methods_number_of_requests_analytics,
    get_methods_requests_per_second_analytics,
    get_methods_response_times_analytics,
)
from apps.analytics.schema.methods_analytics import GetMethodsAnalyticsQuery
from services.analytics.methods import MethodAnalyticsService
from tests.fixtures.domain import END, START, Record


@pytest.mark.parametrize(
    ("controller", "field", "expected"),
    [
        (get_methods_number_of_requests_analytics, "number_of_requests", 1200),
        (get_methods_requests_per_second_analytics, "requests_per_second", 120),
        (get_methods_response_times_analytics, "average_response_time", 85),
    ],
)
async def test_method_analytics_aggregate_each_method(
    controller: Callable,
    field: str,
    expected: float,
    record_factory: Callable[..., Record],
    method_result_record: Record,
    method_results_repository: SimpleNamespace,
) -> None:
    average = record_factory(**{field: expected})
    method_results_repository.filter_with_distinct_by_method.return_value = [
        method_result_record
    ]
    method_results_repository.get_averages_for_method_results.return_value = {
        method_result_record: average
    }
    query = GetMethodsAnalyticsQuery(
        serviceId=7, scenarioId=12, startDatetime=START, endDatetime=END
    )

    response = await controller(
        query, MethodAnalyticsService(results=method_results_repository)
    )

    method_results_repository.filter_with_distinct_by_method.assert_awaited_once_with(
        method=None, protocol=None, service_id=7, scenario_id=12
    )
    method_results_repository.get_averages_for_method_results.assert_awaited_once_with(
        results=[method_result_record],
        service_id=7,
        scenario_id=12,
        start_datetime=START,
        end_datetime=END,
    )
    assert len(response.analytics) == 1
    assert response.analytics[0].method == "GET /api/tests"
    assert getattr(response.analytics[0], field) == expected
