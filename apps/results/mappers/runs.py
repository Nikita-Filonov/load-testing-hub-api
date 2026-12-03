from apps.results.schema.load_test_results.results import (
    CreateLoadTestResultRequest,
    UpdateLoadTestResultRequest,
)
from apps.shared.mappers.metrics import map_metrics
from core.results.fields import NewRunResult, RunResultPatch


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
