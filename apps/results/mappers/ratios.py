from apps.results.schema.ratio_results import (
    CreateRatioResultRequest,
    GetRatioResultResponse,
    RatioResult,
    RatioResultList,
)
from core.results.ratios import NewRatioResult, RatioFields
from infrastructure.postgres.models import RatioResultsModel


def _map_ratio_result(result: RatioResult, *, include_default_id: bool) -> RatioFields:
    fields = RatioFields(
        name=result.name,
        ratio=result.ratio,
        tasks=[
            _map_ratio_result(task, include_default_id=include_default_id)
            for task in result.tasks
        ],
    )
    if include_default_id or "id" in result.model_fields_set:
        fields["id"] = str(result.id)
    return fields


def map_ratio_results(
    results: RatioResultList, *, include_default_id: bool = True
) -> list[RatioFields]:
    return [
        _map_ratio_result(result, include_default_id=include_default_id)
        for result in results.root
    ]


def map_new_ratio_result(request: CreateRatioResultRequest) -> NewRatioResult:
    return NewRatioResult(
        load_test_result_id=request.load_test_result_id,
        ratio_total=map_ratio_results(request.ratio_total),
        ratio_per_class=map_ratio_results(request.ratio_per_class),
    )


def map_ratio_result_response(
    results: RatioResultsModel | None,
) -> GetRatioResultResponse:
    if results is None:
        return GetRatioResultResponse()
    return GetRatioResultResponse(
        ratio_total=RatioResultList.model_validate(results.ratio_total),
        ratio_per_class=RatioResultList.model_validate(results.ratio_per_class),
    )
