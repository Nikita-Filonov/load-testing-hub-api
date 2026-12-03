from collections.abc import Callable
from types import SimpleNamespace

from apps.results.controllers.method_results.details import get_method_result_details
from apps.results.controllers.method_results.results import (
    create_method_results,
    get_method_results,
)
from apps.results.schema.method_results.results import (
    CreateMethodResultsRequest,
    GetMethodResultDetailsQuery,
    GetMethodResultsQuery,
)
from services.results.methods import MethodResultsService
from tests.fixtures.domain import Record, metric_values


async def test_method_results_are_scoped_to_load_test_result(
    method_result_record: Record,
    method_results_repository: SimpleNamespace,
    method_results_service: MethodResultsService,
) -> None:
    method_results_repository.filter_by_load_test_result_id.return_value = [
        method_result_record
    ]

    response = await get_method_results(
        query=GetMethodResultsQuery(loadTestResultId=11), service=method_results_service
    )

    method_results_repository.filter_by_load_test_result_id.assert_awaited_once_with(
        load_test_result_id=11
    )
    assert [
        (result.id, result.method, result.number_of_requests)
        for result in response.results
    ] == [(21, "GET /api/tests", 1000)]


async def test_creating_method_results_attaches_parent_id_and_returns_created_rows(
    method_result_record: Record,
    method_results_repository: SimpleNamespace,
    method_results_service: MethodResultsService,
) -> None:
    method_results_repository.filter_by_load_test_result_id.return_value = [
        method_result_record
    ]
    request = CreateMethodResultsRequest(
        loadTestResultId=11,
        results=[
            {
                **metric_values(),
                "method": "GET /api/tests",
                "protocol": "http",
                "serviceId": 7,
                "scenarioId": 12,
            }
        ],
    )

    response = await create_method_results(
        request=request, service=method_results_service
    )

    method_results_repository.create_multiple.assert_awaited_once()
    created = method_results_repository.create_multiple.await_args.kwargs["data"]
    assert len(created) == 1
    assert created[0]["load_test_result_id"] == 11
    assert created[0]["method"] == "GET /api/tests"
    method_results_repository.filter_by_load_test_result_id.assert_awaited_once_with(
        load_test_result_id=11
    )
    assert [(result.id, result.method) for result in response.results] == [
        (21, "GET /api/tests")
    ]


async def test_method_result_details_compare_average_and_previous(
    record_factory: Callable[..., Record],
    method_result_record: Record,
    method_results_repository: SimpleNamespace,
    method_results_service: MethodResultsService,
) -> None:
    method_results_repository.get_by_id.return_value = method_result_record
    method_results_repository.get_previous.return_value = record_factory(
        id=20, requests_per_second=80
    )
    method_results_repository.get_averages.return_value = record_factory(
        requests_per_second=90
    )

    response = await get_method_result_details(
        method_result_id=21,
        query=GetMethodResultDetailsQuery(scenarioId=12),
        service=method_results_service,
    )

    method_results_repository.get_previous.assert_awaited_once_with(
        method="GET /api/tests",
        protocol="http",
        service_id=7,
        scenario_id=12,
        method_result_id=21,
    )
    method_results_repository.get_averages.assert_awaited_once_with(
        method="GET /api/tests",
        protocol="http",
        service_id=7,
        scenario_id=12,
    )
    assert response.details.id == 21
    previous = response.details.compare.compare_with_previous.model_dump(by_alias=True)
    average = response.details.compare.compare_with_average.model_dump(by_alias=True)
    assert previous["compare"] == 12.5
    assert average["compare"] == 5.55
    assert "requestsPerSecond" not in average
