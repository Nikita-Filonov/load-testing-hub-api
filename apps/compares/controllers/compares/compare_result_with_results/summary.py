from collections import defaultdict
from typing import Sequence

from apps.compares.constants.compare_settings.context import CompareSettingsContext
from apps.compares.schema.compare_settings import CompareSettings
from apps.compares.schema.compares.compare import (
    MethodResultCompare,
    LoadTestResultCompare,
    BuildBaseCompareParams,
    BuildMethodResultCompare,
)
from apps.compares.schema.compares.compare_result_with_results import (
    CompareResultWithResults,
    LoadTestCompareAveragesSummary,
    MethodResultCompareAverageSummary,
    CompareResultWithResultsAverageSummary,
)
from services.postgres.models import LoadTestResultsModel, MethodResultsModel, CompareSettingsModel
from utils.base.average import get_average


def get_method_result_compare_average_summary(
        method_compares: list[MethodResultCompare],
        settings: CompareSettingsModel,
        method_result: MethodResultsModel,
) -> MethodResultCompare:
    average_summary = MethodResultCompareAverageSummary(**{
        metric_key.value: get_average([
            getattr(compare, metric_key.value).expected
            for compare in method_compares
        ])
        for metric_key in MethodResultCompare.get_metric_keys()
    })

    return MethodResultCompare.build(
        BuildMethodResultCompare(
            method=method_result.method,
            context=CompareSettingsContext.COMPARE_RESULT_WITH_RESULTS,
            settings=CompareSettings.model_validate(settings),
            protocol=method_result.protocol,
            actual_instance=method_result,
            expected_instance=average_summary
        )
    )


def get_load_test_compare_averages_summary(
        compares: list[CompareResultWithResults],
        settings: CompareSettingsModel,
        load_test_result: LoadTestResultsModel,
) -> LoadTestResultCompare:
    average_summary = LoadTestCompareAveragesSummary(**{
        metric_key.value: get_average([
            getattr(compare.load_test_result_compare, metric_key.value).expected
            for compare in compares
        ])
        for metric_key in LoadTestResultCompare.get_metric_keys()
    })

    return LoadTestResultCompare.build(
        BuildBaseCompareParams(
            context=CompareSettingsContext.COMPARE_RESULT_WITH_RESULTS,
            settings=CompareSettings.model_validate(settings),
            actual_instance=load_test_result,
            expected_instance=average_summary
        )
    )


def get_compare_result_with_results_average_summary(
        compares: list[CompareResultWithResults],
        settings: CompareSettingsModel,
        method_results: Sequence[MethodResultsModel],
        load_test_result: LoadTestResultsModel,
) -> CompareResultWithResultsAverageSummary:
    compares_by_method: dict[tuple[str, str], list[MethodResultCompare]] = defaultdict(list)
    for compare in compares:
        for method_compare in compare.method_result_compares:
            compares_by_method[method_compare.method, method_compare.protocol].append(method_compare)

    return CompareResultWithResultsAverageSummary(
        method_result_compares=[
            get_method_result_compare_average_summary(
                method_compares=compares_by_method.get((method_result.method, method_result.protocol), []),
                settings=settings,
                method_result=method_result
            )
            for method_result in method_results
        ],
        load_test_result_compare=get_load_test_compare_averages_summary(
            compares=compares, settings=settings, load_test_result=load_test_result
        ),
    )
