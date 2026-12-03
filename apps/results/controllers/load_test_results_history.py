from apps.results.mappers.history import map_history_sample
from apps.results.schema.results_history.base import (
    GetResultsHistoryResponse,
    ResultsHistory,
)
from apps.results.schema.results_history.load_test_results_history import (
    CreateLoadTestResultsHistoryRequest,
    GetLoadTestResultsHistoryQuery,
)
from services.results.history import ResultsHistoryService


async def get_load_test_results_history(
    query: GetLoadTestResultsHistoryQuery, service: ResultsHistoryService
) -> GetResultsHistoryResponse:
    results = await service.list_runs(load_test_result_id=query.load_test_result_id)

    return GetResultsHistoryResponse(
        results=[ResultsHistory.model_validate(result) for result in results]
    )


async def create_load_test_results_history(
    request: CreateLoadTestResultsHistoryRequest, service: ResultsHistoryService
):
    await service.create_runs(
        load_test_result_id=request.load_test_result_id,
        samples=[map_history_sample(result) for result in request.results],
    )
