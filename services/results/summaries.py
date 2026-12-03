from infrastructure.postgres.models import (
    LoadTestResultsModel,
    MethodResultsModel,
)
from infrastructure.postgres.repositories.load_test_results import (
    LoadTestResultsAverages,
)
from infrastructure.postgres.repositories.method_results import MethodResultsAverages
from services.comparisons.compare import (
    BuildBaseCompareParams,
    BuildMethodResultCompare,
)
from services.comparisons.configuration import CompareSettings
from services.comparisons.context import CompareSettingsContext
from services.results.summary_schema import (
    LoadTestResultCompareSimple,
    LoadTestResultSummaryCompare,
    MethodResultCompareSimple,
    MethodResultSummaryCompare,
)


def get_load_test_result_summary_compare(
    result: LoadTestResultsModel,
    previous_result: LoadTestResultsModel | None,
    compare_settings: CompareSettings,
    load_test_result_averages: LoadTestResultsAverages,
) -> LoadTestResultSummaryCompare:
    settings = compare_settings

    return LoadTestResultSummaryCompare(
        previous_id=getattr(previous_result, "id", None),
        compare_with_average=LoadTestResultCompareSimple.build(
            params=BuildBaseCompareParams(
                context=CompareSettingsContext.COMPARE_WITH_AVERAGE,
                settings=settings,
                actual_instance=result,
                expected_instance=load_test_result_averages,
            ),
        ),
        compare_with_previous=LoadTestResultCompareSimple.build(
            params=BuildBaseCompareParams(
                context=CompareSettingsContext.COMPARE_WITH_PREVIOUS,
                settings=settings,
                actual_instance=result,
                expected_instance=previous_result,
            )
        ),
    )


def get_method_result_summary_compare(
    result: MethodResultsModel,
    previous_result: MethodResultsModel | None,
    compare_settings: CompareSettings,
    method_result_averages: MethodResultsAverages,
) -> MethodResultSummaryCompare:
    settings = compare_settings

    return MethodResultSummaryCompare(
        compare_with_average=MethodResultCompareSimple.build(
            params=BuildMethodResultCompare(
                method=result.method,
                context=CompareSettingsContext.COMPARE_WITH_AVERAGE,
                settings=settings,
                protocol=result.protocol,
                actual_instance=result,
                expected_instance=method_result_averages,
            ),
        ),
        compare_with_previous=MethodResultCompareSimple.build(
            params=BuildMethodResultCompare(
                method=result.method,
                context=CompareSettingsContext.COMPARE_WITH_PREVIOUS,
                settings=settings,
                protocol=result.protocol,
                actual_instance=result,
                expected_instance=previous_result,
            )
        ),
    )
