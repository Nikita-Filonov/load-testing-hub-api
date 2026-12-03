from apps.results.controllers.load_test_results.details import to_run_details
from apps.results.mappers.runs import map_new_run_result, map_run_result_patch
from apps.results.schema.load_test_results.results import (
    CreateLoadTestResultRequest,
    GetLoadTestResultDetailsResponse,
    UpdateLoadTestResultQuery,
    UpdateLoadTestResultRequest,
)
from services.results.runs import RunResultsService


async def create_load_test_result(
    request: CreateLoadTestResultRequest,
    service: RunResultsService,
) -> GetLoadTestResultDetailsResponse:
    return to_run_details(item=await service.create(fields=map_new_run_result(request)))


async def delete_load_test_result(
    load_test_result_id: int, service: RunResultsService
) -> None:
    await service.delete(result_id=load_test_result_id)


async def update_load_test_result(
    load_test_result_id: int,
    query: UpdateLoadTestResultQuery,
    request: UpdateLoadTestResultRequest,
    service: RunResultsService,
) -> GetLoadTestResultDetailsResponse:
    result = await service.update(
        result_id=load_test_result_id,
        scenario_id=query.scenario_id,
        fields=map_run_result_patch(request),
    )
    return to_run_details(item=result)
