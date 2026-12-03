from apps.results.mappers.history import map_history_sample
from apps.results.schema.results_history.base import (
    GetResultsHistoryResponse,
    ResultsHistory,
)
from apps.results.schema.results_history.method_results_history import (
    CreateMethodResultsHistoryRequest,
    GetMethodResultsHistoryQuery,
)
from services.results.history import ResultsHistoryService


async def get_method_results_history(
    query: GetMethodResultsHistoryQuery, service: ResultsHistoryService
) -> GetResultsHistoryResponse:
    results = await service.list_methods(method_result_id=query.method_result_id)

    return GetResultsHistoryResponse(
        results=[ResultsHistory.model_validate(result) for result in results]
    )


async def create_method_results_history(
    request: CreateMethodResultsHistoryRequest, service: ResultsHistoryService
):
    await service.create_methods(
        method_result_id=request.method_result_id,
        samples=[map_history_sample(result) for result in request.results],
    )
