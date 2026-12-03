from collections.abc import Callable
from types import SimpleNamespace

from apps.compares.controllers.compares.compare_averages_with_scenario import (
    get_compare_averages_with_scenario,
)
from apps.compares.controllers.compares.compare_method_with_scenario import (
    get_compare_method_with_scenario,
)
from apps.compares.controllers.compares.compare_result_with_averages import (
    get_compare_result_with_averages,
)
from apps.compares.controllers.compares.compare_result_with_results.compares import (
    get_compare_result_with_results,
)
from apps.compares.controllers.compares.compare_result_with_scenario import (
    get_compare_result_with_scenario,
)
from apps.compares.schema.compares.compare_averages_with_scenario import (
    GetCompareAveragesWithScenarioQuery,
)
from apps.compares.schema.compares.compare_method_with_scenario import (
    GetCompareMethodWithScenarioQuery,
)
from apps.compares.schema.compares.compare_result_with_averages import (
    GetCompareResultWithAveragesQuery,
)
from apps.compares.schema.compares.compare_result_with_results import (
    GetCompareResultWithResultsQuery,
)
from apps.compares.schema.compares.compare_result_with_scenario import (
    GetCompareResultWithScenarioQuery,
)
from services.comparisons.runs import RunComparisonService
from services.comparisons.scenarios import ScenarioComparisonService
from tests.fixtures.domain import END, START, Record


async def test_result_comparison_with_averages_combines_load_and_method_metrics(
    run_comparison_service: RunComparisonService,
    record_factory: Callable[..., Record],
    load_result_record: Record,
    method_result_record: Record,
    method_results_repository: SimpleNamespace,
    load_test_results_repository: SimpleNamespace,
) -> None:
    load_test_results_repository.get_by_id.return_value = load_result_record
    load_test_results_repository.get_averages.return_value = record_factory(
        requests_per_second=80
    )
    method_results_repository.filter_by_load_test_result_id.return_value = [
        method_result_record
    ]
    method_results_repository.get_averages_for_method_results.return_value = {
        method_result_record: record_factory(requests_per_second=75)
    }
    query = GetCompareResultWithAveragesQuery(
        loadTestResultId=11, scenarioId=12, startDatetime=START, endDatetime=END
    )

    response = await get_compare_result_with_averages(
        query=query, service=run_comparison_service
    )

    load_test_results_repository.get_averages.assert_awaited_once_with(
        service_id=7, scenario_id=12, start_datetime=START, end_datetime=END
    )
    method_results_repository.get_averages_for_method_results.assert_awaited_once_with(
        results=[method_result_record],
        service_id=7,
        scenario_id=12,
        start_datetime=START,
        end_datetime=END,
    )
    assert response.compare.load_test_result_compare.requests_per_second.expected == 80
    assert response.compare.method_result_compares[0].requests_per_second.expected == 75
    assert response.compare.method_result_compares[0].method == "GET /api/tests"


async def test_result_comparison_with_scenario_uses_scenario_targets(
    scenario_comparison_service: ScenarioComparisonService,
    load_result_record: Record,
    method_result_record: Record,
    method_results_repository: SimpleNamespace,
    scenario_settings_repository: SimpleNamespace,
    load_test_results_repository: SimpleNamespace,
) -> None:
    load_test_results_repository.get_by_id.return_value = load_result_record
    method_results_repository.filter_by_load_test_result_id.return_value = [
        method_result_record
    ]

    response = await get_compare_result_with_scenario(
        query=GetCompareResultWithScenarioQuery(loadTestResultId=11),
        service=scenario_comparison_service,
    )

    scenario_settings_repository.get_or_create.assert_awaited_once_with(scenario_id=12)
    assert response.compare.scenario.id == 12
    assert response.compare.load_test_result_compare.requests_per_second.expected == 80
    assert (
        response.compare.method_result_compares[0].average_response_time.expected == 120
    )


async def test_average_comparison_with_scenario_uses_selected_period(
    scenario_comparison_service: ScenarioComparisonService,
    record_factory: Callable[..., Record],
    scenario_settings_repository: SimpleNamespace,
    load_test_results_repository: SimpleNamespace,
) -> None:
    load_test_results_repository.get_averages.return_value = record_factory(
        requests_per_second=100
    )
    query = GetCompareAveragesWithScenarioQuery(
        serviceId=7, scenarioId=12, startDatetime=START, endDatetime=END
    )

    response = await get_compare_averages_with_scenario(
        query=query, service=scenario_comparison_service
    )

    load_test_results_repository.get_averages.assert_awaited_once_with(
        service_id=7, scenario_id=12, start_datetime=START, end_datetime=END
    )
    assert response.compare.requests_per_second.actual == 100
    assert response.compare.requests_per_second.expected == 80


async def test_method_comparison_with_scenario_uses_matching_method_targets(
    scenario_comparison_service: ScenarioComparisonService,
    record_factory: Callable[..., Record],
    method_results_repository: SimpleNamespace,
    scenario_settings_repository: SimpleNamespace,
) -> None:
    method_results_repository.get_averages.return_value = record_factory(
        requests_per_second=100
    )
    query = GetCompareMethodWithScenarioQuery(
        method="GET /api/tests",
        protocol="http",
        serviceId=7,
        scenarioId=12,
        startDatetime=START,
        endDatetime=END,
    )

    response = await get_compare_method_with_scenario(
        query=query, service=scenario_comparison_service
    )

    method_results_repository.get_averages.assert_awaited_once_with(
        method="GET /api/tests",
        protocol="http",
        service_id=7,
        scenario_id=12,
        start_datetime=START,
        end_datetime=END,
    )
    assert response.compare.method == "GET /api/tests"
    assert response.compare.requests_per_second.expected == 80


async def test_multi_result_comparison_summarizes_each_metric_across_references(
    run_comparison_service: RunComparisonService,
    record_factory: Callable[..., Record],
    load_result_record: Record,
    method_result_record: Record,
    method_results_repository: SimpleNamespace,
    load_test_results_repository: SimpleNamespace,
) -> None:
    earlier = Record(
        **{**load_result_record.__dict__, "id": 9, "requests_per_second": 80}
    )
    later = Record(
        **{**load_result_record.__dict__, "id": 10, "requests_per_second": 160}
    )
    actual_post = record_factory(method="POST /api/tests", protocol="http")
    expected_get_earlier = record_factory(
        method="GET /api/tests", protocol="http", requests_per_second=60
    )
    expected_get_later = record_factory(
        method="GET /api/tests", protocol="http", requests_per_second=100
    )
    expected_post_earlier = record_factory(
        method="POST /api/tests", protocol="http", requests_per_second=90
    )
    expected_post_later = record_factory(
        method="POST /api/tests", protocol="http", requests_per_second=150
    )
    load_test_results_repository.get_by_id.return_value = load_result_record
    load_test_results_repository.filter_by_ids.return_value = [earlier, later]
    method_results_repository.filter_by_load_test_result_id.return_value = [
        method_result_record,
        actual_post,
    ]
    method_results_repository.filter_by_load_test_result_ids_groped.return_value = {
        9: [expected_post_earlier, expected_get_earlier],
        10: [expected_post_later, expected_get_later],
    }

    response = await get_compare_result_with_results(
        query=GetCompareResultWithResultsQuery(
            loadTestResultId=11, compareWithLoadTestResults=[9, 10]
        ),
        service=run_comparison_service,
    )

    load_test_results_repository.filter_by_ids.assert_awaited_once_with(ids=[9, 10])
    assert [item.compare_with_load_test_result.id for item in response.compares] == [
        9,
        10,
    ]
    assert [item.method for item in response.compares[0].method_result_compares] == [
        "GET /api/tests",
        "POST /api/tests",
    ]
    for comparison, expected in zip(response.compares, [(60, 90), (100, 150)]):
        assert (
            tuple(
                metric.requests_per_second.expected
                for metric in comparison.method_result_compares
            )
            == expected
        )

    # Compare against the mean of the raw baselines, rather than averaging percentages.
    summary = response.summary.load_test_result_compare.requests_per_second
    assert (summary.actual, summary.expected, summary.compare) == (100, 120, -16.67)
    methods = {
        item.method: (
            item.requests_per_second.expected,
            item.requests_per_second.compare,
        )
        for item in response.summary.method_result_compares
    }
    assert methods == {"GET /api/tests": (80, 25), "POST /api/tests": (120, -16.67)}
