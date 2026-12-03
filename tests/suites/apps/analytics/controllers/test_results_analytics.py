from collections.abc import Callable
from types import SimpleNamespace

import pytest

from apps.analytics.controllers.average_analytics import get_average_analytics
from apps.analytics.controllers.results_analytics import (
    get_results_number_of_requests_analytics,
    get_results_percentiles_analytics,
    get_results_requests_per_second_analytics,
    get_results_response_times_analytics,
)
from apps.analytics.schema.results_analytics import GetResultsAnalyticsQuery
from services.analytics.results import RunAnalyticsService
from tests.fixtures.domain import END, START, Record


@pytest.mark.parametrize(
    ("controller", "field", "expected"),
    [
        (get_results_percentiles_analytics, "response_time_percentile_95", 125),
        (get_results_number_of_requests_analytics, "number_of_failures", 12),
        (get_results_requests_per_second_analytics, "requests_per_second", 105),
        (get_results_response_times_analytics, "average_response_time", 90),
    ],
)
async def test_result_analytics_preserve_order_and_metric_values(
    controller: Callable,
    field: str,
    expected: float,
    record_factory: Callable[..., Record],
    load_test_results_repository: SimpleNamespace,
) -> None:
    first = record_factory(created_at=START, **{field: expected})
    second = record_factory(created_at=END, **{field: expected + 10})
    load_test_results_repository.filter.return_value = [first, second]
    query = GetResultsAnalyticsQuery(
        serviceId=7, scenarioId=12, startDatetime=START, endDatetime=END
    )

    response = await controller(
        query, RunAnalyticsService(results=load_test_results_repository)
    )

    load_test_results_repository.filter.assert_awaited_once_with(**query.model_dump())
    assert [point.datetime for point in response.analytics] == [START, END]
    assert [getattr(point, field) for point in response.analytics] == [
        expected,
        expected + 10,
    ]


async def test_average_analytics_uses_repository_average_for_requested_period(
    record_factory: Callable[..., Record],
    load_test_results_repository: SimpleNamespace,
) -> None:
    load_test_results_repository.get_averages.return_value = record_factory(
        number_of_users=25, requests_per_second=120, average_response_time=80
    )
    query = GetResultsAnalyticsQuery(
        serviceId=7, scenarioId=12, startDatetime=START, endDatetime=END
    )

    response = await get_average_analytics(
        query=query, service=RunAnalyticsService(results=load_test_results_repository)
    )

    load_test_results_repository.get_averages.assert_awaited_once_with(
        **query.model_dump()
    )
    assert response.analytics.number_of_users == 25
    assert response.analytics.requests_per_second == 120
    assert response.analytics.average_response_time == 80
