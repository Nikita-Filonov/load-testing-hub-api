from apps.compares.schema.compare import LoadTestResultCompare
from apps.compares.schema.compares.compare_averages_with_scenario import (
    GetCompareAveragesWithScenarioQuery,
    GetCompareAveragesWithScenarioResponse,
)
from services.comparisons.scenarios import ScenarioComparisonService


async def get_compare_averages_with_scenario(
    query: GetCompareAveragesWithScenarioQuery, service: ScenarioComparisonService
) -> GetCompareAveragesWithScenarioResponse:
    compare = await service.averages(
        service_id=query.service_id,
        scenario_id=query.scenario_id,
        start_datetime=query.start_datetime,
        end_datetime=query.end_datetime,
    )
    return GetCompareAveragesWithScenarioResponse(
        compare=LoadTestResultCompare.model_validate(compare)
    )
