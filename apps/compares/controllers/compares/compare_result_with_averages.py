from apps.compares.schema.compares.compare_result_with_averages import (
    CompareResultWithAverages,
    GetCompareResultWithAveragesQuery,
    GetCompareResultWithAveragesResponse,
)
from services.comparisons.runs import RunComparisonService


async def get_compare_result_with_averages(
    query: GetCompareResultWithAveragesQuery, service: RunComparisonService
) -> GetCompareResultWithAveragesResponse:
    compare = await service.with_averages(
        load_test_result_id=query.load_test_result_id,
        scenario_id=query.scenario_id,
        start_datetime=query.start_datetime,
        end_datetime=query.end_datetime,
    )
    return GetCompareResultWithAveragesResponse(
        compare=CompareResultWithAverages.model_validate(compare)
    )
