from typing import Annotated

from fastapi import APIRouter, Depends

from apps.results.controllers.method_results_history import (
    create_method_results_history,
    get_method_results_history,
)
from apps.results.schema.results_history.base import GetResultsHistoryResponse
from apps.results.schema.results_history.method_results_history import (
    CreateMethodResultsHistoryRequest,
    GetMethodResultsHistoryQuery,
)
from apps.routes import APIRoutes
from services.results.dependencies import ResultsHistoryServiceDependency

method_results_history_router = APIRouter(
    prefix=APIRoutes.METHOD_RESULTS_HISTORY,
    tags=[APIRoutes.METHOD_RESULTS_HISTORY.as_tag()],
)


@method_results_history_router.get("", response_model=GetResultsHistoryResponse)
async def get_method_results_history_view(
    query: Annotated[
        GetMethodResultsHistoryQuery, Depends(GetMethodResultsHistoryQuery.as_query)
    ],
    service: ResultsHistoryServiceDependency,
):
    return await get_method_results_history(query=query, service=service)


@method_results_history_router.post("")
async def create_method_results_history_view(
    request: CreateMethodResultsHistoryRequest,
    service: ResultsHistoryServiceDependency,
):
    return await create_method_results_history(request=request, service=service)
