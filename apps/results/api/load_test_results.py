from typing import Annotated

from fastapi import APIRouter, Depends

from apps.results.controllers.load_test_results.controllers import (
    create_load_test_result,
    delete_load_test_result,
    update_load_test_result,
)
from apps.results.controllers.load_test_results.details import (
    get_load_test_result_details,
)
from apps.results.controllers.load_test_results.results import get_load_test_results
from apps.results.schema.load_test_results.results import (
    CreateLoadTestResultRequest,
    GetLoadTestResultDetailsQuery,
    GetLoadTestResultDetailsResponse,
    GetLoadTestResultsQuery,
    GetLoadTestResultsResponse,
    UpdateLoadTestResultQuery,
    UpdateLoadTestResultRequest,
)
from apps.routes import APIRoutes
from services.results.dependencies import RunResultsServiceDependency

load_test_results_router = APIRouter(
    prefix=APIRoutes.LOAD_TEST_RESULTS, tags=[APIRoutes.LOAD_TEST_RESULTS.as_tag()]
)


@load_test_results_router.get("", response_model=GetLoadTestResultsResponse)
async def get_load_test_results_view(
    query: Annotated[
        GetLoadTestResultsQuery, Depends(GetLoadTestResultsQuery.as_query)
    ],
    service: RunResultsServiceDependency,
):
    return await get_load_test_results(query=query, service=service)


@load_test_results_router.get(
    "/details/{load_test_result_id}", response_model=GetLoadTestResultDetailsResponse
)
async def get_load_test_result_details_view(
    load_test_result_id: int,
    query: Annotated[
        GetLoadTestResultDetailsQuery, Depends(GetLoadTestResultDetailsQuery.as_query)
    ],
    service: RunResultsServiceDependency,
):
    return await get_load_test_result_details(
        query=query, load_test_result_id=load_test_result_id, service=service
    )


@load_test_results_router.post("", response_model=GetLoadTestResultDetailsResponse)
async def create_load_test_result_view(
    request: CreateLoadTestResultRequest,
    service: RunResultsServiceDependency,
):
    return await create_load_test_result(request=request, service=service)


@load_test_results_router.patch(
    "/{load_test_result_id}", response_model=GetLoadTestResultDetailsResponse
)
async def update_load_test_result_view(
    load_test_result_id: int,
    request: UpdateLoadTestResultRequest,
    query: Annotated[
        UpdateLoadTestResultQuery, Depends(UpdateLoadTestResultQuery.as_query)
    ],
    service: RunResultsServiceDependency,
):
    return await update_load_test_result(
        query=query,
        request=request,
        load_test_result_id=load_test_result_id,
        service=service,
    )


@load_test_results_router.delete("/{load_test_result_id}")
async def delete_load_test_result_view(
    load_test_result_id: int,
    service: RunResultsServiceDependency,
):
    return await delete_load_test_result(
        load_test_result_id=load_test_result_id, service=service
    )
