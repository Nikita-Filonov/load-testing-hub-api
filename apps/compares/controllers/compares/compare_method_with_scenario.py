from apps.compares.schema.compares.compare_method_with_scenario import (
    GetCompareMethodWithScenarioQuery,
    GetCompareMethodWithScenarioResponse,
)
from services.comparisons.scenarios import ScenarioComparisonService


async def get_compare_method_with_scenario(
    query: GetCompareMethodWithScenarioQuery, service: ScenarioComparisonService
) -> GetCompareMethodWithScenarioResponse:
    compare = await service.method(
        query.method,
        query.protocol,
        query.service_id,
        query.scenario_id,
        query.start_datetime,
        query.end_datetime,
    )
    return GetCompareMethodWithScenarioResponse(compare=compare)
