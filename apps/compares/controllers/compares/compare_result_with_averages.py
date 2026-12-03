from apps.compares.schema.compares.compare_result_with_averages import (
    GetCompareResultWithAveragesQuery,
    GetCompareResultWithAveragesResponse,
)
from services.comparisons.runs import RunComparisonService


async def get_compare_result_with_averages(
    query: GetCompareResultWithAveragesQuery, service: RunComparisonService
) -> GetCompareResultWithAveragesResponse:
    compare = await service.with_averages(
        query.load_test_result_id,
        query.scenario_id,
        query.start_datetime,
        query.end_datetime,
    )
    return GetCompareResultWithAveragesResponse(compare=compare)
