from fastapi import APIRouter

from apps.results.controllers.ratio_results import create_ratio_result, get_ratio_result
from apps.results.schema.ratio_results import (
    CreateRatioResultRequest,
    GetRatioResultResponse,
)
from apps.routes import APIRoutes
from services.results.dependencies import RatioResultsServiceDependency

ratio_results_router = APIRouter(
    prefix=APIRoutes.RATIO_RESULTS, tags=[APIRoutes.RATIO_RESULTS.as_tag()]
)


@ratio_results_router.get(
    "/{load_test_result_id}", response_model=GetRatioResultResponse
)
async def get_ratio_result_view(
    load_test_result_id: int,
    service: RatioResultsServiceDependency,
):
    return await get_ratio_result(
        load_test_result_id=load_test_result_id, service=service
    )


@ratio_results_router.post("")
async def create_ratio_result_view(
    request: CreateRatioResultRequest,
    service: RatioResultsServiceDependency,
):
    return await create_ratio_result(request=request, service=service)
