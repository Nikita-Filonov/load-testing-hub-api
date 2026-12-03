from apps.results.schema.method_results.results import (
    CreateMethodResult,
    GetMethodResultDetailsResponse,
    MethodResultDetails,
)
from apps.results.schema.summary import MethodResultSummaryCompare
from apps.shared.mappers.metrics import map_metrics
from core.results.fields import NewMethodResult
from services.results.methods import MethodWithComparison


def map_new_method_result(result: CreateMethodResult) -> NewMethodResult:
    return NewMethodResult(
        method=result.method,
        protocol=result.protocol.value,
        service_id=result.service_id,
        scenario_id=result.scenario_id,
        average_content_length=result.average_content_length,
        **map_metrics(result),
    )


def map_method_result_details(
    result: MethodWithComparison,
) -> GetMethodResultDetailsResponse:
    details = MethodResultDetails.model_validate(result.result)
    details.compare = MethodResultSummaryCompare.model_validate(result.compare)
    return GetMethodResultDetailsResponse(details=details)
