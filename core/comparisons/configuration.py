from collections.abc import Mapping
from dataclasses import dataclass
from typing import Self, cast

from core.comparisons.fields import CompareSettingsThresholds, CompareSettingsWeights
from core.metrics import MetricKey, normalize_metric

# Preserve the order used to sum weights in the public settings contract.
WEIGHT_KEYS = (
    MetricKey.NUMBER_OF_USERS,
    MetricKey.AVERAGE_CONTENT_LENGTH,
    MetricKey.REQUESTS_PER_SECOND,
    MetricKey.FAILURES_PER_SECOND,
    MetricKey.NUMBER_OF_REQUESTS,
    MetricKey.NUMBER_OF_FAILURES,
    MetricKey.MIN_RESPONSE_TIME,
    MetricKey.MAX_RESPONSE_TIME,
    MetricKey.MEDIAN_RESPONSE_TIME,
    MetricKey.AVERAGE_RESPONSE_TIME,
    MetricKey.RESPONSE_TIME_PERCENTILE_50,
    MetricKey.RESPONSE_TIME_PERCENTILE_60,
    MetricKey.RESPONSE_TIME_PERCENTILE_70,
    MetricKey.RESPONSE_TIME_PERCENTILE_80,
    MetricKey.RESPONSE_TIME_PERCENTILE_90,
    MetricKey.RESPONSE_TIME_PERCENTILE_95,
    MetricKey.RESPONSE_TIME_PERCENTILE_99,
    MetricKey.RESPONSE_TIME_PERCENTILE_100,
)


def normalize_weights(weights: CompareSettingsWeights) -> dict[str, float]:
    normalized = {
        key.value: normalize_metric(weights[key.value]) for key in WEIGHT_KEYS
    }
    total = sum(normalized.values())
    if total > 1:
        raise ValueError(f"Sum of metrics weight must not be more than 1, got {total}")
    return normalized


@dataclass(kw_only=True, slots=True)
class CompareSettings:
    service_id: int
    weights: dict[str, float]
    highlight_threshold: dict[str, float]

    @classmethod
    def from_fields(
        cls,
        *,
        service_id: int,
        weights: CompareSettingsWeights,
        highlight_threshold: CompareSettingsThresholds,
    ) -> Self:
        return cls(
            service_id=service_id,
            weights=normalize_weights(weights),
            highlight_threshold=dict(cast(Mapping[str, float], highlight_threshold)),
        )
