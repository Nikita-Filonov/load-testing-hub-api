from apps.results.mappers.methods import map_method_result_details
from apps.results.schema.method_results.results import (
    GetMethodResultDetailsQuery,
    GetMethodResultDetailsResponse,
)
from services.results.methods import MethodResultsService


async def get_method_result_details(
    method_result_id: int,
    query: GetMethodResultDetailsQuery,
    service: MethodResultsService,
) -> GetMethodResultDetailsResponse:
    result = await service.get(
        result_id=method_result_id, scenario_id=query.scenario_id
    )
    return map_method_result_details(result)
