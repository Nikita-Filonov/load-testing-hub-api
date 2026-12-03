from dataclasses import dataclass
from typing import Self

from core.comparisons.scoring import ComparePercentDirection, get_compare_percent
from core.metrics import MetricKey, normalize_metric


@dataclass(frozen=True, slots=True, kw_only=True)
class CompareMetric:
    actual: float
    expected: float
    direction: ComparePercentDirection

    @property
    def compare(self) -> float:
        return get_compare_percent(
            actual=self.actual, expected=self.expected, direction=self.direction
        )

    @classmethod
    def from_values(
        cls,
        *,
        actual: float | None,
        expected: float | None,
        direction: ComparePercentDirection,
    ) -> Self:
        return cls(
            actual=normalize_metric(actual),
            expected=normalize_metric(expected),
            direction=direction,
        )


MAP_METRIC_KEY_TO_COMPARE_PERCENT_DIRECTION: dict[
    MetricKey, ComparePercentDirection
] = {
    MetricKey.NUMBER_OF_USERS: ComparePercentDirection.HIGHER_IS_BETTER,
    MetricKey.MIN_RESPONSE_TIME: ComparePercentDirection.LOWER_IS_BETTER,
    MetricKey.MAX_RESPONSE_TIME: ComparePercentDirection.LOWER_IS_BETTER,
    MetricKey.NUMBER_OF_REQUESTS: ComparePercentDirection.HIGHER_IS_BETTER,
    MetricKey.NUMBER_OF_FAILURES: ComparePercentDirection.LOWER_IS_BETTER,
    MetricKey.REQUESTS_PER_SECOND: ComparePercentDirection.HIGHER_IS_BETTER,
    MetricKey.FAILURES_PER_SECOND: ComparePercentDirection.LOWER_IS_BETTER,
    MetricKey.MEDIAN_RESPONSE_TIME: ComparePercentDirection.LOWER_IS_BETTER,
    MetricKey.AVERAGE_RESPONSE_TIME: ComparePercentDirection.LOWER_IS_BETTER,
    MetricKey.AVERAGE_CONTENT_LENGTH: ComparePercentDirection.HIGHER_IS_BETTER,
    MetricKey.RESPONSE_TIME_PERCENTILE_50: ComparePercentDirection.LOWER_IS_BETTER,
    MetricKey.RESPONSE_TIME_PERCENTILE_60: ComparePercentDirection.LOWER_IS_BETTER,
    MetricKey.RESPONSE_TIME_PERCENTILE_70: ComparePercentDirection.LOWER_IS_BETTER,
    MetricKey.RESPONSE_TIME_PERCENTILE_80: ComparePercentDirection.LOWER_IS_BETTER,
    MetricKey.RESPONSE_TIME_PERCENTILE_90: ComparePercentDirection.LOWER_IS_BETTER,
    MetricKey.RESPONSE_TIME_PERCENTILE_95: ComparePercentDirection.LOWER_IS_BETTER,
    MetricKey.RESPONSE_TIME_PERCENTILE_99: ComparePercentDirection.LOWER_IS_BETTER,
    MetricKey.RESPONSE_TIME_PERCENTILE_100: ComparePercentDirection.LOWER_IS_BETTER,
}
