from apps.results.controllers.load_test_results.details import to_run_details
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
    return to_run_details(await service.create(request.model_dump()))


async def delete_load_test_result(
    load_test_result_id: int, service: RunResultsService
) -> None:
    await service.delete(load_test_result_id)


async def update_load_test_result(
    load_test_result_id: int,
    query: UpdateLoadTestResultQuery,
    request: UpdateLoadTestResultRequest,
    service: RunResultsService,
) -> GetLoadTestResultDetailsResponse:
    result = await service.update(
        load_test_result_id, query.scenario_id, request.model_dump(exclude_unset=True)
    )
    return to_run_details(result)
