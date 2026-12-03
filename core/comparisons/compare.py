from collections.abc import Mapping
from dataclasses import dataclass
from typing import Generic, Self, TypeVar

from core.comparisons.compare_explanation import (
    CompareExplanation,
    CompareExplanationSummary,
)
from core.comparisons.compare_metric import (
    MAP_METRIC_KEY_TO_COMPARE_PERCENT_DIRECTION,
    CompareMetric,
)
from core.comparisons.configuration import CompareSettings
from core.comparisons.context import CompareSettingsContext
from core.comparisons.scoring import (
    ComparePercentWithWeight,
    get_compare_percent_with_weight,
)
from core.metrics import MetricKey
from core.protocols import ProtocolType


@dataclass(frozen=True, slots=True, kw_only=True)
class WeightedMetric(ComparePercentWithWeight):
    key: MetricKey


@dataclass
class GetCompareMetricsParams:
    actual_instance: object | None
    expected_instance: object | None


def _metric_value(source: object | None, key: MetricKey) -> float | None:
    if isinstance(source, Mapping):
        return source.get(key.value)
    return getattr(source, key.value, None)


@dataclass
class BuildBaseCompareParams(GetCompareMetricsParams):
    context: CompareSettingsContext
    settings: CompareSettings


BuildParams = TypeVar("BuildParams", bound=BuildBaseCompareParams)


@dataclass(frozen=True, slots=True, kw_only=True)
class BaseCompare(Generic[BuildParams]):
    context: CompareSettingsContext
    settings: CompareSettings

    min_response_time: CompareMetric
    max_response_time: CompareMetric
    number_of_requests: CompareMetric
    number_of_failures: CompareMetric
    requests_per_second: CompareMetric
    failures_per_second: CompareMetric
    median_response_time: CompareMetric
    average_response_time: CompareMetric
    response_time_percentile_50: CompareMetric
    response_time_percentile_60: CompareMetric
    response_time_percentile_70: CompareMetric
    response_time_percentile_80: CompareMetric
    response_time_percentile_90: CompareMetric
    response_time_percentile_95: CompareMetric
    response_time_percentile_99: CompareMetric
    response_time_percentile_100: CompareMetric

    @classmethod
    def get_metric_keys(cls) -> list[MetricKey]:
        return [
            key
            for key in MetricKey
            if key not in (MetricKey.NUMBER_OF_USERS, MetricKey.AVERAGE_CONTENT_LENGTH)
        ]

    @classmethod
    def get_compare_metrics(
        cls, params: GetCompareMetricsParams
    ) -> dict[str, CompareMetric]:
        return {
            metric_key.value: CompareMetric.from_values(
                actual=_metric_value(params.actual_instance, metric_key),
                expected=_metric_value(params.expected_instance, metric_key),
                direction=MAP_METRIC_KEY_TO_COMPARE_PERCENT_DIRECTION[metric_key],
            )
            for metric_key in cls.get_metric_keys()
        }

    @classmethod
    def build(cls, params: BuildParams) -> Self:
        compare_metrics = cls.get_compare_metrics(params=params)
        return cls(context=params.context, settings=params.settings, **compare_metrics)

    def _weighted_metrics(self) -> list[WeightedMetric]:
        return [
            WeightedMetric(
                key=metric_key,
                weight=weight,
                percent=getattr(self, metric_key.value).compare,
            )
            for metric_key in self.get_metric_keys()
            if (weight := self.settings.weights[metric_key.value])
        ]

    @property
    def compare(self) -> float:
        return get_compare_percent_with_weight(compares=self._weighted_metrics())

    @property
    def explanation(self) -> CompareExplanationSummary:
        terms = self._weighted_metrics()
        return CompareExplanationSummary(
            compare=get_compare_percent_with_weight(compares=terms),
            explanations=[
                CompareExplanation(
                    metric=term.key,
                    weight=term.weight,
                    compare=term.percent,
                )
                for term in terms
            ],
        )

    @property
    def highlight(self) -> bool:
        return self.compare <= self.settings.highlight_threshold[self.context.value]


@dataclass
class BuildMethodResultCompare(BuildBaseCompareParams):
    method: str
    protocol: str


@dataclass(frozen=True, slots=True, kw_only=True)
class MethodResultCompare(BaseCompare[BuildMethodResultCompare]):
    method: str
    protocol: ProtocolType
    average_content_length: CompareMetric

    @classmethod
    def get_metric_keys(cls) -> list[MetricKey]:
        return [*BaseCompare.get_metric_keys(), MetricKey.AVERAGE_CONTENT_LENGTH]

    @classmethod
    def build(cls, params: BuildMethodResultCompare) -> Self:
        compare_metrics = cls.get_compare_metrics(params=params)
        return cls(
            method=params.method,
            context=params.context,
            settings=params.settings,
            protocol=ProtocolType(params.protocol),
            **compare_metrics,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class LoadTestResultCompare(BaseCompare[BuildBaseCompareParams]):
    number_of_users: CompareMetric

    @classmethod
    def get_metric_keys(cls) -> list[MetricKey]:
        return [*BaseCompare.get_metric_keys(), MetricKey.NUMBER_OF_USERS]
