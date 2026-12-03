import pytest

from utils.base.compare import (
    ComparePercentDirection,
    ComparePercentWithWeight,
    get_compare_percent,
    get_compare_percent_with_weight,
)


@pytest.mark.parametrize(
    ("direction", "actual", "expected"),
    [
        (ComparePercentDirection.HIGHER_IS_BETTER, 125, 25.0),
        (ComparePercentDirection.HIGHER_IS_BETTER, 75, -25.0),
        (ComparePercentDirection.LOWER_IS_BETTER, 125, -25.0),
        (ComparePercentDirection.LOWER_IS_BETTER, 75, 25.0),
        (ComparePercentDirection.HIGHER_IS_BETTER, 100, 0.0),
    ],
)
def test_compare_percent_respects_metric_direction(
    direction: ComparePercentDirection, actual: float, expected: float
) -> None:
    assert get_compare_percent(actual, 100, direction) == expected


@pytest.mark.parametrize(("actual", "baseline"), [(125, 0), (0, 100), (0, 0)])
def test_compare_percent_is_neutral_when_either_value_is_zero(
    actual: float, baseline: float
) -> None:
    assert (
        get_compare_percent(actual, baseline, ComparePercentDirection.HIGHER_IS_BETTER)
        == 0.0
    )


def test_compare_percent_is_rounded_to_two_decimal_places() -> None:
    assert get_compare_percent(4, 3, ComparePercentDirection.HIGHER_IS_BETTER) == 33.33
    assert get_compare_percent(4, 3, ComparePercentDirection.LOWER_IS_BETTER) == -33.33


def test_weighted_compare_combines_signed_values_and_rounds_the_final_score() -> None:
    compares = [
        ComparePercentWithWeight(0.65, 12.34),
        ComparePercentWithWeight(0.35, -50.01),
        ComparePercentWithWeight(0.0, 999),
    ]
    assert get_compare_percent_with_weight(compares) == -9.48


@pytest.mark.parametrize("weight", [0.9999995, 1.0000005])
def test_weighted_compare_accepts_small_floating_point_deviations(
    weight: float,
) -> None:
    assert get_compare_percent_with_weight([ComparePercentWithWeight(weight, 10)]) == 10


@pytest.mark.parametrize("weights", [(), (0.5,), (0.999998,), (1.000002,), (0.6, 0.6)])
def test_weighted_compare_rejects_totals_outside_its_tolerance(
    weights: tuple[float, ...],
) -> None:
    compares = [ComparePercentWithWeight(weight, 20) for weight in weights]
    with pytest.raises(ValueError, match="Sum of metrics weight"):
        get_compare_percent_with_weight(compares)
