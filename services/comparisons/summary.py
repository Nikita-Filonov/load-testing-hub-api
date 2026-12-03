from collections import defaultdict
from typing import Sequence

from infrastructure.postgres.models import (
    LoadTestResultsModel,
    MethodResultsModel,
)
from services.comparisons.compare import (
    BaseCompare,
    BuildBaseCompareParams,
    BuildMethodResultCompare,
    LoadTestResultCompare,
    MethodResultCompare,
)
from services.comparisons.configuration import CompareSettings
from services.comparisons.context import CompareSettingsContext
from services.comparisons.outcomes import RunComparisonMetrics, RunComparisonReference
from tools.protocols import MethodKey
from tools.schema.metrics.base import MetricKey, MetricsSchema
from tools.schema.metrics.content_length import ContentLengthSchema
from tools.schema.metrics.number_of_users import NumberOfUsersSchema


class MethodResultCompareAverageSummary(MetricsSchema, ContentLengthSchema):
    pass


class LoadTestCompareAveragesSummary(MetricsSchema, NumberOfUsersSchema):
    pass


def _average_expected_metrics(
    *, comparisons: Sequence[BaseCompare], metric_keys: Sequence[MetricKey]
) -> dict[str, float]:
    averages = {}
    for key in metric_keys:
        values = [getattr(comparison, key.value).expected for comparison in comparisons]
        averages[key.value] = sum(values) / len(values) if values else 0.0

    return averages


def _summarize_method(
    method_compares: list[MethodResultCompare],
    settings: CompareSettings,
    method_result: MethodResultsModel,
) -> MethodResultCompare:
    averages = _average_expected_metrics(
        comparisons=method_compares,
        metric_keys=MethodResultCompare.get_metric_keys(),
    )

    return MethodResultCompare.build(
        params=BuildMethodResultCompare(
            method=method_result.method,
            context=CompareSettingsContext.COMPARE_RESULT_WITH_RESULTS,
            settings=settings,
            protocol=method_result.protocol,
            actual_instance=method_result,
            expected_instance=MethodResultCompareAverageSummary(**averages),
        )
    )


def _summarize_run(
    compares: list[RunComparisonReference],
    settings: CompareSettings,
    load_test_result: LoadTestResultsModel,
) -> LoadTestResultCompare:
    averages = _average_expected_metrics(
        comparisons=[reference.load_test_result_compare for reference in compares],
        metric_keys=LoadTestResultCompare.get_metric_keys(),
    )

    return LoadTestResultCompare.build(
        params=BuildBaseCompareParams(
            context=CompareSettingsContext.COMPARE_RESULT_WITH_RESULTS,
            settings=settings,
            actual_instance=load_test_result,
            expected_instance=LoadTestCompareAveragesSummary(**averages),
        )
    )


def summarize_run_comparisons(
    compares: list[RunComparisonReference],
    settings: CompareSettings,
    method_results: Sequence[MethodResultsModel],
    load_test_result: LoadTestResultsModel,
) -> RunComparisonMetrics:
    compares_by_method: dict[MethodKey, list[MethodResultCompare]] = defaultdict(list)
    for compare in compares:
        for method_compare in compare.method_result_compares:
            key = MethodKey(
                method=method_compare.method, protocol=method_compare.protocol
            )
            compares_by_method[key].append(method_compare)

    return RunComparisonMetrics(
        method_result_compares=[
            _summarize_method(
                method_compares=compares_by_method.get(
                    MethodKey(
                        method=method_result.method, protocol=method_result.protocol
                    ),
                    [],
                ),
                settings=settings,
                method_result=method_result,
            )
            for method_result in method_results
        ],
        load_test_result_compare=_summarize_run(
            compares=compares, settings=settings, load_test_result=load_test_result
        ),
    )
