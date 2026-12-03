from collections.abc import Callable
from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from apps.compares.controllers.compares.compare_results_history.compare_load_test_results_history import (
    get_compare_load_test_results_history_number_of_requests,
    get_compare_load_test_results_history_number_of_users,
    get_compare_load_test_results_history_requests_per_second,
    get_compare_load_test_results_history_response_times,
)
from apps.compares.controllers.compares.compare_results_history.compare_method_results_history import (
    get_compare_method_results_history_number_of_requests,
    get_compare_method_results_history_number_of_users,
    get_compare_method_results_history_requests_per_second,
    get_compare_method_results_history_response_times,
)
from apps.compares.schema.compares.compare_results_history.compare_load_test_results_history import (
    GetCompareLoadTestResultsHistoryQuery,
)
from apps.compares.schema.compares.compare_results_history.compare_method_results_history import (
    GetCompareMethodResultsHistoryQuery,
)
from services.comparisons.history import ComparisonHistoryService
from tests.fixtures.domain import START, Record


@pytest.mark.parametrize(
    ("controller", "field"),
    [
        (
            get_compare_load_test_results_history_number_of_requests,
            "number_of_requests",
        ),
        (get_compare_load_test_results_history_number_of_users, "number_of_users"),
        (
            get_compare_load_test_results_history_requests_per_second,
            "requests_per_second",
        ),
        (get_compare_load_test_results_history_response_times, "average_response_time"),
    ],
)
async def test_load_result_history_aligns_series_to_shortest_reference(
    controller: Callable,
    field: str,
    record_factory: Callable[..., Record],
    load_test_results_repository: SimpleNamespace,
) -> None:
    current = [
        record_factory(
            datetime=START + timedelta(minutes=minute), **{field: 100 + minute}
        )
        for minute in (0, 1, 2)
    ]
    reference = [
        record_factory(
            datetime=START + timedelta(minutes=minute), **{field: 80 + minute}
        )
        for minute in (0, 1)
    ]
    history_repository = SimpleNamespace(
        filter_by_load_test_result_id=AsyncMock(return_value=current),
        group_by_run_id=AsyncMock(return_value={9: reference}),
    )
    load_test_results_repository.index_by_ids.return_value = {
        9: Record(id=9, trigger_ci_project_version="release-v0")
    }

    response = await controller(
        query=GetCompareLoadTestResultsHistoryQuery(
            loadTestResultId=11, compareWithLoadTestResults=[9]
        ),
        service=ComparisonHistoryService(
            runs=load_test_results_repository,
            run_history=history_repository,
            methods=SimpleNamespace(),
            method_history=SimpleNamespace(),
        ),
    )

    history_repository.filter_by_load_test_result_id.assert_awaited_once_with(
        load_test_result_id=11
    )
    history_repository.group_by_run_id.assert_awaited_once_with(
        load_test_result_ids=[9]
    )
    assert [series.title for series in response.compares] == ["Current", "release-v0"]
    assert [len(series.results) for series in response.compares] == [2, 2]
    assert getattr(response.compares[0].results[0].metrics, field) == 100
    assert getattr(response.compares[1].results[0].metrics, field) == 80


@pytest.mark.parametrize(
    ("controller", "field"),
    [
        (get_compare_method_results_history_number_of_requests, "number_of_requests"),
        (get_compare_method_results_history_number_of_users, "number_of_users"),
        (get_compare_method_results_history_requests_per_second, "requests_per_second"),
        (get_compare_method_results_history_response_times, "average_response_time"),
    ],
)
@pytest.mark.parametrize(
    ("method", "protocol", "version", "current_title", "reference_title"),
    [
        (
            "GET /api/tests",
            "http",
            "release-v0",
            "Current: GET /api/tests",
            "release-v0: GET /api/tests",
        ),
        ("pkg.Tests/List", "grpc", None, "Current: List", "#9: List"),
    ],
)
async def test_method_history_matches_method_ids_and_uses_short_title(
    method: str,
    protocol: str,
    version: str | None,
    current_title: str,
    reference_title: str,
    controller: Callable,
    field: str,
    record_factory: Callable[..., Record],
    method_results_repository: SimpleNamespace,
) -> None:
    current = [
        record_factory(
            datetime=START + timedelta(minutes=minute), **{field: 100 + minute}
        )
        for minute in (0, 1, 2)
    ]
    reference = [record_factory(datetime=START, **{field: 80})]
    history_repository = SimpleNamespace(
        filter_by_method_result_id=AsyncMock(return_value=current),
        group_by_method_result_id=AsyncMock(return_value={20: reference}),
    )
    method_results_repository.get_by_method.return_value = Record(
        id=21, method=method, protocol=protocol
    )
    method_results_repository.index_for_runs.return_value = {
        20: Record(
            id=20,
            method=method,
            protocol=protocol,
            load_test_result=Record(id=9, trigger_ci_project_version=version),
        )
    }

    response = await controller(
        query=GetCompareMethodResultsHistoryQuery(
            method=method, loadTestResultId=11, compareWithLoadTestResults=[9]
        ),
        service=ComparisonHistoryService(
            runs=SimpleNamespace(),
            run_history=SimpleNamespace(),
            methods=method_results_repository,
            method_history=history_repository,
        ),
    )

    method_results_repository.get_by_method.assert_awaited_once_with(
        method=method, load_test_result_id=11, protocol=None
    )
    method_results_repository.index_for_runs.assert_awaited_once_with(
        method=method, protocol=protocol, load_test_result_ids=[9]
    )
    history_repository.group_by_method_result_id.assert_awaited_once_with(
        method_result_ids=[20]
    )
    assert [series.title for series in response.compares] == [
        current_title,
        reference_title,
    ]
    assert [len(series.results) for series in response.compares] == [1, 1]
    assert getattr(response.compares[0].results[0].metrics, field) == 100
    assert getattr(response.compares[1].results[0].metrics, field) == 80
