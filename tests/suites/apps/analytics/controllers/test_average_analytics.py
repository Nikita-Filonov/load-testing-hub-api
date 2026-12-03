from types import SimpleNamespace

import pytest

from apps.analytics.controllers.average_analytics import get_average_analytics
from apps.analytics.schema.results_analytics import GetResultsAnalyticsQuery
from infrastructure.postgres.repositories.load_test_results import (
    LoadTestResultsAverages,
)
from services.analytics.results import RunAnalyticsService
from tests.fixtures.domain import END, START


@pytest.mark.parametrize(
    ("averages", "expected"),
    [
        (
            LoadTestResultsAverages(
                number_of_users=15,
                number_of_requests=2700,
                requests_per_second=45.678,
                average_response_time=84.123,
                response_time_percentile_95=125.349,
            ),
            {
                "numberOfUsers": 15,
                "numberOfRequests": 2700,
                "requestsPerSecond": 45.68,
                "averageResponseTime": 84.12,
                "responseTimePercentile95": 125.35,
            },
        ),
        (
            LoadTestResultsAverages(
                number_of_users=None,
                number_of_requests=None,
                requests_per_second=None,
                average_response_time=None,
                response_time_percentile_95=None,
            ),
            {
                "numberOfUsers": 0,
                "numberOfRequests": 0,
                "requestsPerSecond": 0,
                "averageResponseTime": 0,
                "responseTimePercentile95": 0,
            },
        ),
    ],
)
async def test_average_analytics_maps_sql_values_for_the_requested_scope(
    averages: LoadTestResultsAverages,
    expected: dict[str, float],
    load_test_results_repository: SimpleNamespace,
) -> None:
    load_test_results_repository.get_averages.return_value = averages
    query = GetResultsAnalyticsQuery(
        serviceId=7, scenarioId=12, startDatetime=START, endDatetime=END
    )

    response = await get_average_analytics(
        query=query, service=RunAnalyticsService(results=load_test_results_repository)
    )

    load_test_results_repository.get_averages.assert_awaited_once_with(
        service_id=7, scenario_id=12, start_datetime=START, end_datetime=END
    )
    actual = response.analytics.model_dump(by_alias=True)
    assert {metric: actual[metric] for metric in expected} == expected
