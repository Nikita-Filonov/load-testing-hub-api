from apps.results.schema.load_test_results.results import (
    GetLoadTestResultDetailsQuery,
    GetLoadTestResultDetailsResponse,
    LoadTestResultDetails,
)
from apps.results.schema.summary import LoadTestResultSummaryCompare
from services.results.runs import RunResultsService, RunWithComparison


def to_run_details(item: RunWithComparison) -> GetLoadTestResultDetailsResponse:
    details = LoadTestResultDetails.model_validate(item.result)
    details.compare = LoadTestResultSummaryCompare.model_validate(item.compare)
    return GetLoadTestResultDetailsResponse(details=details)


async def get_load_test_result_details(
    load_test_result_id: int,
    query: GetLoadTestResultDetailsQuery,
    service: RunResultsService,
) -> GetLoadTestResultDetailsResponse:
    return to_run_details(
        item=await service.get(
            result_id=load_test_result_id, scenario_id=query.scenario_id
        )
    )
