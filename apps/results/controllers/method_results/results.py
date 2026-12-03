from apps.results.schema.method_results.results import (
    CreateMethodResultsRequest,
    CreateMethodResultsResponse,
    GetMethodResultsQuery,
    GetMethodResultsResponse,
    MethodResult,
    ShortMethodResult,
)
from services.results.methods import MethodResultsService


async def get_method_results(
    query: GetMethodResultsQuery, service: MethodResultsService
) -> GetMethodResultsResponse:
    results = await service.list_for_run(query.load_test_result_id)
    return GetMethodResultsResponse(
        results=[MethodResult.model_validate(result) for result in results]
    )


async def create_method_results(
    request: CreateMethodResultsRequest,
    service: MethodResultsService,
) -> CreateMethodResultsResponse:
    results = await service.create(
        request.load_test_result_id, [row.model_dump() for row in request.results]
    )
    return CreateMethodResultsResponse(
        results=[ShortMethodResult.model_validate(result) for result in results]
    )
