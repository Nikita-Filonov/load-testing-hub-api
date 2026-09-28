import pytest

from utils.base.compare import (
    ComparePercentDirection,
    ComparePercentWithWeight,
    get_compare_percent,
    get_compare_percent_with_weight,
)


@pytest.mark.parametrize(
    ("direction", "expected"),
    [
        (ComparePercentDirection.HIGHER_IS_BETTER, 25.0),
        (ComparePercentDirection.LOWER_IS_BETTER, -25.0),
    ],
)
def test_compare_percent_respects_direction(direction: ComparePercentDirection, expected: float) -> None:
    assert get_compare_percent(125, 100, direction) == expected


def test_compare_percent_with_zero_baseline() -> None:
    assert get_compare_percent(125, 0, ComparePercentDirection.HIGHER_IS_BETTER) == 0.0


def test_weighted_compare_requires_weights_to_sum_to_one() -> None:
    compares = [ComparePercentWithWeight(0.25, 20), ComparePercentWithWeight(0.75, -10)]
    assert get_compare_percent_with_weight(compares) == -2.5

    with pytest.raises(ValueError, match="Sum of metrics weight"):
        get_compare_percent_with_weight([ComparePercentWithWeight(0.5, 20)])
