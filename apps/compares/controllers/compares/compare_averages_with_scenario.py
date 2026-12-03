from apps.compares.schema.compares.compare_averages_with_scenario import (
    GetCompareAveragesWithScenarioQuery,
    GetCompareAveragesWithScenarioResponse,
)
from services.comparisons.scenarios import ScenarioComparisonService


async def get_compare_averages_with_scenario(
    query: GetCompareAveragesWithScenarioQuery, service: ScenarioComparisonService
) -> GetCompareAveragesWithScenarioResponse:
    compare = await service.averages(
        query.service_id, query.scenario_id, query.start_datetime, query.end_datetime
    )
    return GetCompareAveragesWithScenarioResponse(compare=compare)
