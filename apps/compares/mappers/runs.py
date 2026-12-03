from apps.compares.schema.compares.compare_result_with_results import (
    CompareResultWithResults,
    CompareResultWithResultsAverageSummary,
    GetCompareResultWithResultsResponse,
)
from services.comparisons.outcomes import RunComparisonResult


def map_run_comparisons(
    result: RunComparisonResult,
) -> GetCompareResultWithResultsResponse:
    return GetCompareResultWithResultsResponse(
        summary=CompareResultWithResultsAverageSummary.model_validate(result.summary),
        compares=[
            CompareResultWithResults.model_validate(item) for item in result.comparisons
        ],
    )
