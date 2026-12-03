from typing import Annotated

from fastapi import APIRouter, Depends

from apps.results.controllers.exception_results import (
    create_exception_results,
    get_exception_result_details,
    get_exception_results,
)
from apps.results.schema.exception_results import (
    CreateExceptionResultsRequest,
    GetExceptionResultDetailsResponse,
    GetExceptionResultsQuery,
    GetExceptionResultsResponse,
)
from apps.routes import APIRoutes
from services.results.dependencies import ExceptionResultsServiceDependency

exception_results_router = APIRouter(
    prefix=APIRoutes.EXCEPTION_RESULTS, tags=[APIRoutes.EXCEPTION_RESULTS.as_tag()]
)


@exception_results_router.get("", response_model=GetExceptionResultsResponse)
async def get_exception_results_view(
    query: Annotated[
        GetExceptionResultsQuery, Depends(GetExceptionResultsQuery.as_query)
    ],
    service: ExceptionResultsServiceDependency,
):
    return await get_exception_results(query=query, service=service)


@exception_results_router.get(
    "/details/{exception_result_id}", response_model=GetExceptionResultDetailsResponse
)
async def get_exception_result_details_view(
    exception_result_id: int,
    service: ExceptionResultsServiceDependency,
):
    return await get_exception_result_details(
        exception_result_id=exception_result_id, service=service
    )


@exception_results_router.post("")
async def create_exception_results_view(
    request: CreateExceptionResultsRequest,
    service: ExceptionResultsServiceDependency,
):
    return await create_exception_results(request=request, service=service)
