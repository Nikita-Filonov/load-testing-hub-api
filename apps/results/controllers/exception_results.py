from apps.results.schema.exception_results import (
    CreateExceptionResultsRequest,
    ExceptionResult,
    ExceptionResultDetails,
    GetExceptionResultDetailsResponse,
    GetExceptionResultsQuery,
    GetExceptionResultsResponse,
)
from services.results.exceptions import ExceptionResultsService


async def get_exception_results(
    query: GetExceptionResultsQuery, service: ExceptionResultsService
) -> GetExceptionResultsResponse:
    results = await service.list_for_run(load_test_result_id=query.load_test_result_id)

    return GetExceptionResultsResponse(
        results=[ExceptionResult.model_validate(result) for result in results]
    )


async def get_exception_result_details(
    exception_result_id: int, service: ExceptionResultsService
) -> GetExceptionResultDetailsResponse:
    result = await service.get(result_id=exception_result_id)

    return GetExceptionResultDetailsResponse(
        details=ExceptionResultDetails.model_validate(result)
    )


async def create_exception_results(
    request: CreateExceptionResultsRequest, service: ExceptionResultsService
):
    await service.create(
        load_test_result_id=request.load_test_result_id,
        rows=[
            {
                "message": result.message,
                "details": result.details,
                "number_of_exceptions": result.number_of_exceptions,
            }
            for result in request.results
        ],
    )
