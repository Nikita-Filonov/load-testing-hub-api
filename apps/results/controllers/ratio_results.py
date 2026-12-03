from apps.results.mappers.ratios import map_new_ratio_result, map_ratio_result_response
from apps.results.schema.ratio_results import (
    CreateRatioResultRequest,
    GetRatioResultResponse,
)
from services.results.ratios import RatioResultsService


async def get_ratio_result(
    load_test_result_id: int, service: RatioResultsService
) -> GetRatioResultResponse:
    results = await service.get(load_test_result_id=load_test_result_id)
    return map_ratio_result_response(results)


async def create_ratio_result(
    request: CreateRatioResultRequest, service: RatioResultsService
):
    await service.create(fields=map_new_ratio_result(request))
