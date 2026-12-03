from dataclasses import dataclass
from typing import Generic, Self, TypeVar

from pydantic import BaseModel, ConfigDict, Field, computed_field

from services.comparisons.compare_explanation import (
    CompareExplanation,
    CompareExplanationSummary,
)
from services.comparisons.compare_metric import (
    MAP_METRIC_KEY_TO_COMPARE_PERCENT_DIRECTION,
    CompareMetric,
)
from services.comparisons.configuration import CompareSettings
from services.comparisons.context import CompareSettingsContext
from services.comparisons.scoring import (
    ComparePercentWithWeight,
    get_compare_percent_with_weight,
)
from tools.protocols import ProtocolType
from tools.schema.metrics.base import MetricKey, MetricName


@dataclass(frozen=True, slots=True, kw_only=True)
class WeightedMetric(ComparePercentWithWeight):
    key: MetricKey


@dataclass
class GetCompareMetricsParams:
    actual_instance: object | None
    expected_instance: object | None

    @property
    def actual_fallback(self) -> float | None:
        return None if self.actual_instance else 0.0

    @property
    def expected_fallback(self) -> float | None:
        return None if self.expected_instance else 0.0


@dataclass
class BuildBaseCompareParams(GetCompareMetricsParams):
    context: CompareSettingsContext
    settings: CompareSettings


BuildParams = TypeVar("BuildParams", bound=BuildBaseCompareParams)


class BaseCompare(BaseModel, Generic[BuildParams]):
    model_config = ConfigDict(populate_by_name=True)

    context: CompareSettingsContext = Field(exclude=True)
    settings: CompareSettings = Field(exclude=True)

    min_response_time: CompareMetric = Field(alias="minResponseTime")
    max_response_time: CompareMetric = Field(alias="maxResponseTime")
    number_of_requests: CompareMetric = Field(alias="numberOfRequests")
    number_of_failures: CompareMetric = Field(alias="numberOfFailures")
    requests_per_second: CompareMetric = Field(alias="requestsPerSecond")
    failures_per_second: CompareMetric = Field(alias="failuresPerSecond")
    median_response_time: CompareMetric = Field(alias="medianResponseTime")
    average_response_time: CompareMetric = Field(alias="averageResponseTime")
    response_time_percentile_50: CompareMetric = Field(alias="responseTimePercentile50")
    response_time_percentile_60: CompareMetric = Field(alias="responseTimePercentile60")
    response_time_percentile_70: CompareMetric = Field(alias="responseTimePercentile70")
    response_time_percentile_80: CompareMetric = Field(alias="responseTimePercentile80")
    response_time_percentile_90: CompareMetric = Field(alias="responseTimePercentile90")
    response_time_percentile_95: CompareMetric = Field(alias="responseTimePercentile95")
    response_time_percentile_99: CompareMetric = Field(alias="responseTimePercentile99")
    response_time_percentile_100: CompareMetric = Field(
        alias="responseTimePercentile100"
    )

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
            metric_key.value: CompareMetric(
                actual=getattr(
                    params.actual_instance, metric_key.value, params.actual_fallback
                ),
                expected=getattr(
                    params.expected_instance, metric_key.value, params.expected_fallback
                ),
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
            if (weight := getattr(self.settings.weights, metric_key.value))
        ]

    @computed_field(alias="compare")  # type: ignore[prop-decorator]
    @property
    def compare(self) -> float:
        return get_compare_percent_with_weight(compares=self._weighted_metrics())

    @computed_field(alias="explanation")  # type: ignore[prop-decorator]
    @property
    def explanation(self) -> CompareExplanationSummary:
        terms = self._weighted_metrics()
        return CompareExplanationSummary(
            compare=get_compare_percent_with_weight(compares=terms),
            explanations=[
                CompareExplanation(
                    metric=MetricName[term.key.name],
                    weight=term.weight,
                    compare=term.percent,
                )
                for term in terms
            ],
        )

    @computed_field(alias="highlight")  # type: ignore[prop-decorator]
    @property
    def highlight(self) -> bool:
        return self.compare <= getattr(self.settings.highlight_threshold, self.context)


@dataclass
class BuildMethodResultCompare(BuildBaseCompareParams):
    method: str
    protocol: str


class MethodResultCompare(BaseCompare[BuildMethodResultCompare]):
    method: str
    protocol: ProtocolType
    average_content_length: CompareMetric = Field(alias="averageContentLength")

    @classmethod
    def get_metric_keys(cls) -> list[MetricKey]:
        return [*super().get_metric_keys(), MetricKey.AVERAGE_CONTENT_LENGTH]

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


class LoadTestResultCompare(BaseCompare[BuildBaseCompareParams]):
    number_of_users: CompareMetric = Field(alias="numberOfUsers")

    @classmethod
    def get_metric_keys(cls) -> list[MetricKey]:
        return [*super().get_metric_keys(), MetricKey.NUMBER_OF_USERS]
