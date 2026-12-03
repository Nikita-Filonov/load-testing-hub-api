from apps.results.schema.load_test_results.results import (
    GetLoadTestResultsQuery,
    GetLoadTestResultsResponse,
    LoadTestResult,
)
from services.results.runs import RunResultsFilter, RunResultsService


async def get_load_test_results(
    query: GetLoadTestResultsQuery, service: RunResultsService
) -> GetLoadTestResultsResponse:
    results, total = await service.list(filters=RunResultsFilter(**query.model_dump()))
    items = []
    for result in results:
        item = LoadTestResult.model_validate(result.result)
        item.compare = result.compare
        items.append(item)
    return GetLoadTestResultsResponse(
        items=items, total=total, limit=query.limit, offset=query.offset
    )
