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
    results = await service.list_runs(query.load_test_result_id)

    return GetResultsHistoryResponse(
        results=[ResultsHistory.model_validate(result) for result in results]
    )


async def create_load_test_results_history(
    request: CreateLoadTestResultsHistoryRequest, service: ResultsHistoryService
):
    await service.create_runs(
        request.load_test_result_id, [result.model_dump() for result in request.results]
    )
