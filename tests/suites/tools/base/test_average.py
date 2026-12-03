import pytest

from tools.base.average import get_average


@pytest.mark.parametrize(
    ("values", "expected"),
    [([], 0.0), ([5], 5.0), ([1, 2, 6], 3.0), ([0, 1.5, 2], 7 / 6), ([-3.5, 2], -0.75)],
)
def test_average(values: list[int | float], expected: float) -> None:
    assert get_average(values) == pytest.approx(expected)
