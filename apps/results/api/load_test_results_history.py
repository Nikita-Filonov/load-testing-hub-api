from typing import Annotated

from fastapi import APIRouter, Depends

from apps.results.controllers.load_test_results_history import (
    create_load_test_results_history,
    get_load_test_results_history,
)
from apps.results.schema.results_history.base import GetResultsHistoryResponse
from apps.results.schema.results_history.load_test_results_history import (
    CreateLoadTestResultsHistoryRequest,
    GetLoadTestResultsHistoryQuery,
)
from apps.routes import APIRoutes
from services.results.dependencies import ResultsHistoryServiceDependency

load_test_results_history_router = APIRouter(
    prefix=APIRoutes.LOAD_TEST_RESULTS_HISTORY,
    tags=[APIRoutes.LOAD_TEST_RESULTS_HISTORY.as_tag()],
)


@load_test_results_history_router.get("", response_model=GetResultsHistoryResponse)
async def get_load_test_results_history_view(
    query: Annotated[
        GetLoadTestResultsHistoryQuery, Depends(GetLoadTestResultsHistoryQuery.as_query)
    ],
    service: ResultsHistoryServiceDependency,
):
    return await get_load_test_results_history(query=query, service=service)


@load_test_results_history_router.post("")
async def create_load_test_results_history_view(
    request: CreateLoadTestResultsHistoryRequest,
    service: ResultsHistoryServiceDependency,
):
    return await create_load_test_results_history(request=request, service=service)
