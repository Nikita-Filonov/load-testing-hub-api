from collections.abc import Callable
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from apps.results.controllers.exception_results import (
    create_exception_results,
    get_exception_result_details,
    get_exception_results,
)
from apps.results.controllers.load_test_results_history import (
    create_load_test_results_history,
    get_load_test_results_history,
)
from apps.results.controllers.method_results_history import (
    create_method_results_history,
    get_method_results_history,
)
from apps.results.controllers.ratio_results import create_ratio_result, get_ratio_result
from apps.results.schema.exception_results import (
    CreateExceptionResultsRequest,
    GetExceptionResultsQuery,
)
from apps.results.schema.ratio_results import CreateRatioResultRequest
from apps.results.schema.results_history.base import ResultsHistory
from apps.results.schema.results_history.load_test_results_history import (
    CreateLoadTestResultsHistoryRequest,
    GetLoadTestResultsHistoryQuery,
)
from apps.results.schema.results_history.method_results_history import (
    CreateMethodResultsHistoryRequest,
    GetMethodResultsHistoryQuery,
)
from services.results.exceptions import ExceptionResultsService
from services.results.history import ResultsHistoryService
from services.results.ratios import RatioResultsService
from tests.fixtures.domain import START, Record, metric_values


@pytest.mark.parametrize("kind", ["load", "method"])
async def test_result_history_read_and_write_preserves_parent_and_metrics(
    kind: str,
    record_factory: Callable[..., Record],
) -> None:
    history = record_factory(datetime=START)
    repository = SimpleNamespace(
        filter_by_load_test_result_id=AsyncMock(return_value=[history]),
        filter_by_method_result_id=AsyncMock(return_value=[history]),
        create_multiple=AsyncMock(),
    )
    service = ResultsHistoryService(runs=repository, methods=repository)
    if kind == "load":
        response = await get_load_test_results_history(
            query=GetLoadTestResultsHistoryQuery(loadTestResultId=11), service=service
        )
        request = CreateLoadTestResultsHistoryRequest(
            loadTestResultId=11,
            results=[ResultsHistory(datetime=START, **metric_values())],
        )
        await create_load_test_results_history(request=request, service=service)
        repository.filter_by_load_test_result_id.assert_awaited_once_with(
            load_test_result_id=11
        )
        parent_field = "load_test_result_id"
    else:
        response = await get_method_results_history(
            query=GetMethodResultsHistoryQuery(methodResultId=21), service=service
        )
        request = CreateMethodResultsHistoryRequest(
            methodResultId=21,
            results=[ResultsHistory(datetime=START, **metric_values())],
        )
        await create_method_results_history(request=request, service=service)
        repository.filter_by_method_result_id.assert_awaited_once_with(
            method_result_id=21
        )
        parent_field = "method_result_id"

    assert response.results[0].requests_per_second == 100
    created = repository.create_multiple.await_args.kwargs["samples"]
    assert len(created) == 1
    assert repository.create_multiple.await_args.kwargs[parent_field] == (
        11 if kind == "load" else 21
    )
    assert created[0] == request.results[0].model_dump()


async def test_exception_results_list_details_and_bulk_create() -> None:
    record = Record(
        id=31, message="Timeout", details="After 30s", number_of_exceptions=4
    )
    repository = SimpleNamespace(
        filter_by_load_test_result_id=AsyncMock(return_value=[record]),
        get_by_id=AsyncMock(return_value=record),
        create_multiple=AsyncMock(),
    )
    request = CreateExceptionResultsRequest(
        loadTestResultId=11,
        results=[
            {"message": "Timeout", "details": "After 30s", "numberOfExceptions": 4}
        ],
    )

    service = ExceptionResultsService(results=repository)
    listed = await get_exception_results(
        query=GetExceptionResultsQuery(loadTestResultId=11), service=service
    )
    detailed = await get_exception_result_details(
        exception_result_id=31, service=service
    )
    await create_exception_results(request=request, service=service)

    repository.filter_by_load_test_result_id.assert_awaited_once_with(
        load_test_result_id=11
    )
    repository.get_by_id.assert_awaited_once_with(exception_result_id=31)
    assert listed.results[0].number_of_exceptions == 4
    assert detailed.details.details == "After 30s"
    assert (
        repository.create_multiple.await_args.kwargs["data"][0]["load_test_result_id"]
        == 11
    )


async def test_ratio_result_handles_absent_result_and_serializes_new_result() -> None:
    repository = SimpleNamespace(
        get_by_load_test_result_id=AsyncMock(return_value=None), create=AsyncMock()
    )

    service = RatioResultsService(results=repository)
    missing = await get_ratio_result(load_test_result_id=11, service=service)
    request = CreateRatioResultRequest(
        loadTestResultId=11,
        ratioTotal=[{"name": "read_task", "ratio": 0.7, "tasks": []}],
        ratioPerClass=[],
    )
    await create_ratio_result(request=request, service=service)
    repository.get_by_load_test_result_id.return_value = Record(
        ratio_total=request.ratio_total, ratio_per_class=request.ratio_per_class
    )
    found = await get_ratio_result(load_test_result_id=11, service=service)

    assert missing.ratio_total.root == []
    assert found.ratio_total.root[0].name == "ReadTask"
    repository.create.assert_awaited_once_with(data=request.model_dump(mode="json"))
