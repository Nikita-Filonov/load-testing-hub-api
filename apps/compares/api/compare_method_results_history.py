from typing import Annotated

from fastapi import APIRouter, Depends

from apps.compares.controllers.compares.compare_results_history.compare_method_results_history import (
    get_compare_method_results_history_number_of_requests,
    get_compare_method_results_history_number_of_users,
    get_compare_method_results_history_requests_per_second,
    get_compare_method_results_history_response_times,
)
from apps.compares.schema.compares.compare_results_history.base import (
    GetCompareResultsHistoryNumberOfRequestsResponse,
    GetCompareResultsHistoryNumberOfUsersResponse,
    GetCompareResultsHistoryRequestsPerSecondResponse,
    GetCompareResultsHistoryResponseTimesResponse,
)
from apps.compares.schema.compares.compare_results_history.compare_method_results_history import (
    GetCompareMethodResultsHistoryQuery,
)
from apps.routes import APIRoutes
from services.comparisons.dependencies import ComparisonHistoryServiceDependency

compare_method_results_history_router = APIRouter(
    prefix=APIRoutes.COMPARES, tags=[APIRoutes.COMPARES.as_tag()]
)


@compare_method_results_history_router.get(
    "/compare-method-results-history-response-times",
    response_model=GetCompareResultsHistoryResponseTimesResponse,
)
async def get_compare_method_results_history_response_times_view(
    query: Annotated[
        GetCompareMethodResultsHistoryQuery,
        Depends(GetCompareMethodResultsHistoryQuery.as_query),
    ],
    service: ComparisonHistoryServiceDependency,
):
    return await get_compare_method_results_history_response_times(
        query=query, service=service
    )


@compare_method_results_history_router.get(
    "/compare-method-results-history-number-of-users",
    response_model=GetCompareResultsHistoryNumberOfUsersResponse,
)
async def get_compare_method_results_history_number_of_users_view(
    query: Annotated[
        GetCompareMethodResultsHistoryQuery,
        Depends(GetCompareMethodResultsHistoryQuery.as_query),
    ],
    service: ComparisonHistoryServiceDependency,
):
    return await get_compare_method_results_history_number_of_users(
        query=query, service=service
    )


@compare_method_results_history_router.get(
    "/compare-method-results-history-number-of-requests",
    response_model=GetCompareResultsHistoryNumberOfRequestsResponse,
)
async def get_compare_method_results_history_number_of_requests_view(
    query: Annotated[
        GetCompareMethodResultsHistoryQuery,
        Depends(GetCompareMethodResultsHistoryQuery.as_query),
    ],
    service: ComparisonHistoryServiceDependency,
):
    return await get_compare_method_results_history_number_of_requests(
        query=query, service=service
    )


@compare_method_results_history_router.get(
    "/compare-method-results-history-requests-per-second",
    response_model=GetCompareResultsHistoryRequestsPerSecondResponse,
)
async def get_compare_method_results_history_requests_per_second_view(
    query: Annotated[
        GetCompareMethodResultsHistoryQuery,
        Depends(GetCompareMethodResultsHistoryQuery.as_query),
    ],
    service: ComparisonHistoryServiceDependency,
):
    return await get_compare_method_results_history_requests_per_second(
        query=query, service=service
    )
