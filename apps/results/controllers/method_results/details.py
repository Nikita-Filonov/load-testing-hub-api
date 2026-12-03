from apps.results.schema.method_results.results import (
    GetMethodResultDetailsQuery,
    GetMethodResultDetailsResponse,
    MethodResultDetails,
)
from apps.results.schema.summary import MethodResultSummaryCompare
from services.results.methods import MethodResultsService


async def get_method_result_details(
    method_result_id: int,
    query: GetMethodResultDetailsQuery,
    service: MethodResultsService,
) -> GetMethodResultDetailsResponse:
    result = await service.get(
        result_id=method_result_id, scenario_id=query.scenario_id
    )
    details = MethodResultDetails.model_validate(result.result)
    details.compare = MethodResultSummaryCompare.model_validate(result.compare)
    return GetMethodResultDetailsResponse(details=details)
