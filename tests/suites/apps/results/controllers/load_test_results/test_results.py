from collections.abc import Callable
from types import SimpleNamespace

from apps.results.controllers.load_test_results.controllers import (
    create_load_test_result,
    delete_load_test_result,
    update_load_test_result,
)
from apps.results.controllers.load_test_results.details import (
    get_load_test_result_details,
)
from apps.results.controllers.load_test_results.results import get_load_test_results
from apps.results.schema.load_test_results.results import (
    CreateLoadTestResultRequest,
    GetLoadTestResultDetailsQuery,
    GetLoadTestResultsQuery,
    UpdateLoadTestResultQuery,
    UpdateLoadTestResultRequest,
)
from core.pagination import Page
from services.results.runs import RunResultsService
from tests.fixtures.domain import END, START, Record, metric_values


def _list_query(limit: int = 1, offset: int = 0) -> GetLoadTestResultsQuery:
    return GetLoadTestResultsQuery(
        serviceId=7,
        scenarioId=12,
        limit=limit,
        offset=offset,
        startedAt=None,
        finishedAt=None,
        triggerCIProjectVersion=None,
    )


async def test_result_list_trims_extra_page_item_and_compares_to_previous(
    record_factory: Callable[..., Record],
    load_result_record: Record,
    run_results_service: RunResultsService,
    load_test_results_repository: SimpleNamespace,
) -> None:
    load_result_record.requests_per_second = 120
    load_result_record.average_response_time = 80
    previous = record_factory(id=10, requests_per_second=100, average_response_time=100)
    load_test_results_repository.filter_with_pagination.return_value = Page(
        items=[load_result_record, previous],
        total=8,
    )
    load_test_results_repository.get_averages.return_value = record_factory()
    query = _list_query(offset=2)

    response = await get_load_test_results(query=query, service=run_results_service)

    load_test_results_repository.filter_with_pagination.assert_awaited_once_with(
        **query.model_dump()
    )
    load_test_results_repository.get_averages.assert_awaited_once_with(
        service_id=7, scenario_id=12
    )
    assert (response.total, response.limit, response.offset) == (8, 1, 2)
    assert len(response.items) == 1
    assert response.items[0].id == 11
    assert response.items[0].compare.previous_id == 10
    assert response.items[0].compare.compare_with_previous.compare == 20


async def test_result_list_accepts_empty_page(
    record_factory: Callable[..., Record],
    run_results_service: RunResultsService,
    load_test_results_repository: SimpleNamespace,
) -> None:
    load_test_results_repository.filter_with_pagination.return_value = Page(
        items=[], total=0
    )
    load_test_results_repository.get_averages.return_value = record_factory()

    response = await get_load_test_results(
        query=_list_query(), service=run_results_service
    )

    assert response.items == []
    assert response.total == 0


async def test_result_details_include_average_and_previous_comparison(
    record_factory: Callable[..., Record],
    load_result_record: Record,
    run_results_service: RunResultsService,
    load_test_results_repository: SimpleNamespace,
) -> None:
    previous = record_factory(id=10, requests_per_second=80)
    load_test_results_repository.get_by_id.return_value = load_result_record
    load_test_results_repository.get_previous.return_value = previous
    load_test_results_repository.get_averages.return_value = record_factory(
        requests_per_second=80
    )

    response = await get_load_test_result_details(
        load_test_result_id=11,
        query=GetLoadTestResultDetailsQuery(scenarioId=12),
        service=run_results_service,
    )

    load_test_results_repository.get_previous.assert_awaited_once_with(
        service_id=7, scenario_id=12, load_test_result_id=11
    )
    assert response.details.id == 11
    assert response.details.duration == 3600
    assert response.details.compare.previous_id == 10
    average = response.details.compare.compare_with_average.model_dump(by_alias=True)
    assert average["compare"] == 12.5
    assert "requestsPerSecond" not in average


async def test_result_create_update_and_delete_use_expected_repository_calls(
    record_factory: Callable[..., Record],
    load_result_record: Record,
    run_results_service: RunResultsService,
    load_test_results_repository: SimpleNamespace,
    method_results_repository: SimpleNamespace,
) -> None:
    load_test_results_repository.create.return_value = load_result_record
    load_test_results_repository.get_by_id.return_value = load_result_record
    load_test_results_repository.get_averages.return_value = record_factory()
    request = CreateLoadTestResultRequest(
        **metric_values(),
        serviceId=7,
        scenarioId=12,
        startedAt=START,
        finishedAt=END,
        triggerCIJobUrl=None,
        triggerCIPipelineUrl=None,
        triggerCIProjectVersion=None,
        loadTestsCIJobUrl=None,
        loadTestsCIPipelineUrl=None,
    )

    created = await create_load_test_result(
        request=request, service=run_results_service
    )
    updated = await update_load_test_result(
        load_test_result_id=11,
        query=UpdateLoadTestResultQuery(scenarioId=12),
        request=UpdateLoadTestResultRequest(comment="Reviewed"),
        service=run_results_service,
    )
    await delete_load_test_result(load_test_result_id=11, service=run_results_service)

    load_test_results_repository.create.assert_awaited_once_with(
        data=request.model_dump()
    )
    load_test_results_repository.update.assert_awaited_once_with(
        load_test_result_id=11, data={"comment": "Reviewed"}
    )
    method_results_repository.delete.assert_awaited_once_with(load_test_result_id=11)
    load_test_results_repository.delete.assert_awaited_once_with(load_test_result_id=11)
    assert created.details.id == updated.details.id == 11
