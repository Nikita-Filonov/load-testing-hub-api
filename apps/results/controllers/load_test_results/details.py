from apps.results.mappers.runs import map_run_details
from apps.results.schema.load_test_results.results import (
    GetLoadTestResultDetailsQuery,
    GetLoadTestResultDetailsResponse,
)
from services.results.runs import RunResultsService


async def get_load_test_result_details(
    load_test_result_id: int,
    query: GetLoadTestResultDetailsQuery,
    service: RunResultsService,
) -> GetLoadTestResultDetailsResponse:
    return map_run_details(
        item=await service.get(
            result_id=load_test_result_id, scenario_id=query.scenario_id
        )
    )
