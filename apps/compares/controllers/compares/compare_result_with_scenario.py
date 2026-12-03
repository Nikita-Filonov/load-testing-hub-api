from apps.compares.schema.compares.compare_result_with_scenario import (
    CompareResultWithScenario,
    GetCompareResultWithScenarioQuery,
    GetCompareResultWithScenarioResponse,
)
from services.comparisons.scenarios import ScenarioComparisonService


async def get_compare_result_with_scenario(
    query: GetCompareResultWithScenarioQuery, service: ScenarioComparisonService
) -> GetCompareResultWithScenarioResponse:
    compare = await service.run(load_test_result_id=query.load_test_result_id)
    return GetCompareResultWithScenarioResponse(
        compare=CompareResultWithScenario.model_validate(compare)
    )
