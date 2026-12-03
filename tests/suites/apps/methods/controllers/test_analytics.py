from collections.abc import Callable
from types import SimpleNamespace

import pytest

from apps.methods.controllers.methods.analytics import (
    get_method_details_number_of_requests_analytics,
    get_method_details_percentiles_analytics,
    get_method_details_requests_per_second_analytics,
    get_method_details_response_times_analytics,
)
from apps.methods.schema.methods.analytics import GetMethodDetailsAnalyticsQuery
from services.analytics.methods import MethodAnalyticsService
from tests.fixtures.domain import END, START, Record


@pytest.mark.parametrize(
    ("controller", "field", "expected"),
    [
        (get_method_details_percentiles_analytics, "response_time_percentile_99", 130),
        (get_method_details_number_of_requests_analytics, "number_of_requests", 1200),
        (get_method_details_requests_per_second_analytics, "failures_per_second", 3),
        (get_method_details_response_times_analytics, "median_response_time", 90),
    ],
)
async def test_method_detail_analytics_filter_method_and_period(
    controller: Callable,
    field: str,
    expected: float,
    record_factory: Callable[..., Record],
    method_results_repository: SimpleNamespace,
) -> None:
    method_results_repository.filter.return_value = [
        record_factory(created_at=START, **{field: expected})
    ]
    query = GetMethodDetailsAnalyticsQuery(
        method="GET /api/tests",
        serviceId=7,
        scenarioId=12,
        startDatetime=START,
        endDatetime=END,
    )

    response = await controller(
        query, MethodAnalyticsService(results=method_results_repository)
    )

    method_results_repository.filter.assert_awaited_once_with(
        method="GET /api/tests",
        protocol=None,
        service_id=7,
        scenario_id=12,
        start_datetime=START,
        end_datetime=END,
    )
    assert len(response.analytics) == 1
    assert response.analytics[0].datetime == START
    assert getattr(response.analytics[0], field) == expected
