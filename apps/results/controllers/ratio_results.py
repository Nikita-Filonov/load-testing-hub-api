from apps.results.mappers.ratios import map_new_ratio_result
from apps.results.schema.ratio_results import (
    CreateRatioResultRequest,
    GetRatioResultResponse,
    RatioResultList,
)
from services.results.ratios import RatioResultsService


async def get_ratio_result(
    load_test_result_id: int, service: RatioResultsService
) -> GetRatioResultResponse:
    results = await service.get(load_test_result_id=load_test_result_id)
    if results is None:
        return GetRatioResultResponse()

    return GetRatioResultResponse(
        ratio_total=RatioResultList.model_validate(results.ratio_total),
        ratio_per_class=RatioResultList.model_validate(results.ratio_per_class),
    )


async def create_ratio_result(
    request: CreateRatioResultRequest, service: RatioResultsService
):
    await service.create(fields=map_new_ratio_result(request))
