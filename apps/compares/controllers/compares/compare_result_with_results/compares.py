from apps.compares.schema.compares.compare_result_with_results import (
    CompareResultWithResults,
    CompareResultWithResultsAverageSummary,
    GetCompareResultWithResultsQuery,
    GetCompareResultWithResultsResponse,
)
from services.comparisons.runs import RunComparisonService


async def get_compare_result_with_results(
    query: GetCompareResultWithResultsQuery, service: RunComparisonService
) -> GetCompareResultWithResultsResponse:
    result = await service.with_runs(
        load_test_result_id=query.load_test_result_id,
        reference_ids=query.compare_with_load_test_results,
    )
    return GetCompareResultWithResultsResponse(
        summary=CompareResultWithResultsAverageSummary.model_validate(result.summary),
        compares=[
            CompareResultWithResults.model_validate(item) for item in result.comparisons
        ],
    )
