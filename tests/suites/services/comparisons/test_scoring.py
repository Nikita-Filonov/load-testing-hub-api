import pytest

from services.comparisons.scoring import (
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
    assert (
        get_compare_percent(actual=actual, expected=100, direction=direction)
        == expected
    )


@pytest.mark.parametrize(("actual", "baseline"), [(125, 0), (0, 100), (0, 0)])
def test_compare_percent_is_neutral_when_either_value_is_zero(
    actual: float, baseline: float
) -> None:
    assert (
        get_compare_percent(
            actual=actual,
            expected=baseline,
            direction=ComparePercentDirection.HIGHER_IS_BETTER,
        )
        == 0.0
    )


def test_compare_percent_is_rounded_to_two_decimal_places() -> None:
    assert (
        get_compare_percent(
            actual=4, expected=3, direction=ComparePercentDirection.HIGHER_IS_BETTER
        )
        == 33.33
    )
    assert (
        get_compare_percent(
            actual=4, expected=3, direction=ComparePercentDirection.LOWER_IS_BETTER
        )
        == -33.33
    )


def test_weighted_compare_combines_signed_values_and_rounds_the_final_score() -> None:
    compares = [
        ComparePercentWithWeight(weight=0.65, percent=12.34),
        ComparePercentWithWeight(weight=0.35, percent=-50.01),
        ComparePercentWithWeight(weight=0.0, percent=999),
    ]
    assert get_compare_percent_with_weight(compares) == -9.48


@pytest.mark.parametrize("weight", [0.9999995, 1.0000005])
def test_weighted_compare_accepts_small_floating_point_deviations(
    weight: float,
) -> None:
    assert (
        get_compare_percent_with_weight(
            [ComparePercentWithWeight(weight=weight, percent=10)]
        )
        == 10
    )


def test_weighted_compare_uses_supplied_weights_without_renormalizing() -> None:
    assert (
        get_compare_percent_with_weight(
            [ComparePercentWithWeight(weight=0.5, percent=20)]
        )
        == 10
    )
    assert get_compare_percent_with_weight([]) == 0
