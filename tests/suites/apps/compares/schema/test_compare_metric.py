import pytest

from apps.compares.schema.compare import CompareMetric as CompareMetricSchema
from core.comparisons.compare_metric import (
    MAP_METRIC_KEY_TO_COMPARE_PERCENT_DIRECTION,
    CompareMetric,
)
from core.comparisons.scoring import ComparePercentDirection
from core.metrics import MetricKey


def test_metric_directions_cover_all_metrics() -> None:
    higher_is_better = {
        MetricKey.NUMBER_OF_USERS,
        MetricKey.NUMBER_OF_REQUESTS,
        MetricKey.REQUESTS_PER_SECOND,
        MetricKey.AVERAGE_CONTENT_LENGTH,
    }
    directions = MAP_METRIC_KEY_TO_COMPARE_PERCENT_DIRECTION

    assert set(directions) == set(MetricKey)
    assert {
        key
        for key, direction in directions.items()
        if direction == ComparePercentDirection.HIGHER_IS_BETTER
    } == (higher_is_better)
    assert {
        key
        for key, direction in directions.items()
        if direction == ComparePercentDirection.LOWER_IS_BETTER
    } == (set(MetricKey) - higher_is_better)


@pytest.mark.parametrize(
    ("actual", "expected", "payload"),
    [
        (101.004, 100.001, {"actual": 101.0, "expected": 100.0, "compare": 1.0}),
        (None, 40, {"actual": 0.0, "expected": 40.0, "compare": 0.0}),
        (40, None, {"actual": 40.0, "expected": 0.0, "compare": 0.0}),
    ],
)
def test_comparison_normalizes_inputs_before_scoring_and_serializes_only_public_fields(
    actual: float | None, expected: float | None, payload: dict[str, float]
) -> None:
    metric = CompareMetric.from_values(
        actual=actual,
        expected=expected,
        direction=ComparePercentDirection.HIGHER_IS_BETTER,
    )
    assert (
        CompareMetricSchema.model_validate(metric).model_dump(by_alias=True) == payload
    )
