from apps.compares.schema.compare import MethodResultCompare
from apps.compares.schema.compares.compare_method_with_scenario import (
    GetCompareMethodWithScenarioQuery,
    GetCompareMethodWithScenarioResponse,
)
from services.comparisons.scenarios import ScenarioComparisonService


async def get_compare_method_with_scenario(
    query: GetCompareMethodWithScenarioQuery, service: ScenarioComparisonService
) -> GetCompareMethodWithScenarioResponse:
    compare = await service.method(
        method=query.method,
        protocol=query.protocol,
        service_id=query.service_id,
        scenario_id=query.scenario_id,
        start_datetime=query.start_datetime,
        end_datetime=query.end_datetime,
    )
    return GetCompareMethodWithScenarioResponse(
        compare=MethodResultCompare.model_validate(compare)
    )
