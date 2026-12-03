from apps.results.schema.load_test_results.results import (
    GetLoadTestResultsQuery,
    GetLoadTestResultsResponse,
    LoadTestResult,
)
from apps.results.schema.summary import LoadTestResultSummaryCompare
from services.results.runs import RunResultsFilter, RunResultsService


async def get_load_test_results(
    query: GetLoadTestResultsQuery, service: RunResultsService
) -> GetLoadTestResultsResponse:
    filters = RunResultsFilter(
        limit=query.limit,
        offset=query.offset,
        service_id=query.service_id,
        scenario_id=query.scenario_id,
        started_at=query.started_at,
        finished_at=query.finished_at,
        trigger_ci_project_version=query.trigger_ci_project_version,
    )
    page = await service.list(filters=filters)
    items = []
    for result in page.items:
        item = LoadTestResult.model_validate(result.result)
        item.compare = LoadTestResultSummaryCompare.model_validate(result.compare)
        items.append(item)
    return GetLoadTestResultsResponse(
        items=items, total=page.total, limit=query.limit, offset=query.offset
    )
