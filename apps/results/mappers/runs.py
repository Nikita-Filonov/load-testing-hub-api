from apps.results.schema.load_test_results.results import (
    CreateLoadTestResultRequest,
    GetLoadTestResultDetailsResponse,
    GetLoadTestResultsResponse,
    LoadTestResult,
    LoadTestResultDetails,
    UpdateLoadTestResultRequest,
)
from apps.results.schema.summary import LoadTestResultSummaryCompare
from apps.shared.mappers.metrics import map_metrics
from core.pagination import Page
from core.results.fields import NewRunResult, RunResultPatch
from services.results.runs import RunWithComparison


def map_new_run_result(request: CreateLoadTestResultRequest) -> NewRunResult:
    return NewRunResult(
        service_id=request.service_id,
        scenario_id=request.scenario_id,
        started_at=request.started_at,
        finished_at=request.finished_at,
        trigger_ci_job_url=request.trigger_ci_job_url,
        trigger_ci_pipeline_url=request.trigger_ci_pipeline_url,
        trigger_ci_project_version=request.trigger_ci_project_version,
        load_tests_ci_job_url=request.load_tests_ci_job_url,
        load_tests_ci_pipeline_url=request.load_tests_ci_pipeline_url,
        number_of_users=request.number_of_users,
        **map_metrics(request),
    )


def map_run_result_patch(request: UpdateLoadTestResultRequest) -> RunResultPatch:
    if "comment" in request.model_fields_set:
        return RunResultPatch(comment=request.comment)
    return RunResultPatch()


def map_run_details(item: RunWithComparison) -> GetLoadTestResultDetailsResponse:
    details = LoadTestResultDetails.model_validate(item.result)
    details.compare = LoadTestResultSummaryCompare.model_validate(item.compare)
    return GetLoadTestResultDetailsResponse(details=details)


def map_run_page(
    page: Page[RunWithComparison], *, limit: int, offset: int
) -> GetLoadTestResultsResponse:
    items = []
    for result in page.items:
        item = LoadTestResult.model_validate(result.result)
        item.compare = LoadTestResultSummaryCompare.model_validate(result.compare)
        items.append(item)
    return GetLoadTestResultsResponse(
        items=items, total=page.total, limit=limit, offset=offset
    )
