from typing import Annotated

from fastapi import APIRouter, Depends

from apps.results.controllers.method_results.details import get_method_result_details
from apps.results.controllers.method_results.results import (
    create_method_results,
    get_method_results,
)
from apps.results.schema.method_results.results import (
    CreateMethodResultsRequest,
    CreateMethodResultsResponse,
    GetMethodResultDetailsQuery,
    GetMethodResultDetailsResponse,
    GetMethodResultsQuery,
    GetMethodResultsResponse,
)
from apps.routes import APIRoutes
from services.results.dependencies import MethodResultsServiceDependency

method_results_router = APIRouter(
    prefix=APIRoutes.METHOD_RESULTS, tags=[APIRoutes.METHOD_RESULTS.as_tag()]
)


@method_results_router.get("", response_model=GetMethodResultsResponse)
async def get_method_results_view(
    query: Annotated[GetMethodResultsQuery, Depends(GetMethodResultsQuery.as_query)],
    service: MethodResultsServiceDependency,
):
    return await get_method_results(query=query, service=service)


@method_results_router.get(
    "/details/{method_result_id}", response_model=GetMethodResultDetailsResponse
)
async def get_method_result_details_view(
    method_result_id: int,
    query: Annotated[
        GetMethodResultDetailsQuery, Depends(GetMethodResultDetailsQuery.as_query)
    ],
    service: MethodResultsServiceDependency,
):
    return await get_method_result_details(
        query=query, method_result_id=method_result_id, service=service
    )


@method_results_router.post("", response_model=CreateMethodResultsResponse)
async def create_method_results_view(
    request: CreateMethodResultsRequest,
    service: MethodResultsServiceDependency,
):
    return await create_method_results(request=request, service=service)
