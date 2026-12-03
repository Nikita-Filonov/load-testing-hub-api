from collections import defaultdict
from typing import Sequence

from infrastructure.postgres.models import (
    LoadTestResultsModel,
    MethodResultsModel,
)
from services.comparisons.compare import (
    BuildBaseCompareParams,
    BuildMethodResultCompare,
    LoadTestResultCompare,
    MethodResultCompare,
)
from services.comparisons.configuration import CompareSettings
from services.comparisons.context import CompareSettingsContext
from services.comparisons.outcomes import RunComparisonMetrics, RunComparisonReference
from tools.base.average import get_average
from tools.schema.metrics.base import MetricsSchema
from tools.schema.metrics.content_length import ContentLengthSchema
from tools.schema.metrics.number_of_users import NumberOfUsersSchema


class MethodResultCompareAverageSummary(MetricsSchema, ContentLengthSchema):
    pass


class LoadTestCompareAveragesSummary(MetricsSchema, NumberOfUsersSchema):
    pass


def get_method_result_compare_average_summary(
    method_compares: list[MethodResultCompare],
    settings: CompareSettings,
    method_result: MethodResultsModel,
) -> MethodResultCompare:
    average_summary = MethodResultCompareAverageSummary(
        **{
            metric_key.value: get_average(
                items=[
                    getattr(compare, metric_key.value).expected
                    for compare in method_compares
                ]
            )
            for metric_key in MethodResultCompare.get_metric_keys()
        }
    )

    return MethodResultCompare.build(
        params=BuildMethodResultCompare(
            method=method_result.method,
            context=CompareSettingsContext.COMPARE_RESULT_WITH_RESULTS,
            settings=settings,
            protocol=method_result.protocol,
            actual_instance=method_result,
            expected_instance=average_summary,
        )
    )


def get_load_test_compare_averages_summary(
    compares: list[RunComparisonReference],
    settings: CompareSettings,
    load_test_result: LoadTestResultsModel,
) -> LoadTestResultCompare:
    average_summary = LoadTestCompareAveragesSummary(
        **{
            metric_key.value: get_average(
                items=[
                    getattr(compare.load_test_result_compare, metric_key.value).expected
                    for compare in compares
                ]
            )
            for metric_key in LoadTestResultCompare.get_metric_keys()
        }
    )

    return LoadTestResultCompare.build(
        params=BuildBaseCompareParams(
            context=CompareSettingsContext.COMPARE_RESULT_WITH_RESULTS,
            settings=settings,
            actual_instance=load_test_result,
            expected_instance=average_summary,
        )
    )


def get_compare_result_with_results_average_summary(
    compares: list[RunComparisonReference],
    settings: CompareSettings,
    method_results: Sequence[MethodResultsModel],
    load_test_result: LoadTestResultsModel,
) -> RunComparisonMetrics:
    compares_by_method: dict[tuple[str, str], list[MethodResultCompare]] = defaultdict(
        list
    )
    for compare in compares:
        for method_compare in compare.method_result_compares:
            compares_by_method[method_compare.method, method_compare.protocol].append(
                method_compare
            )

    return RunComparisonMetrics(
        method_result_compares=[
            get_method_result_compare_average_summary(
                method_compares=compares_by_method.get(
                    (method_result.method, method_result.protocol), []
                ),
                settings=settings,
                method_result=method_result,
            )
            for method_result in method_results
        ],
        load_test_result_compare=get_load_test_compare_averages_summary(
            compares=compares, settings=settings, load_test_result=load_test_result
        ),
    )
