import pytest

from utils.base.average import get_average


@pytest.mark.parametrize(
    ("values", "expected"),
    [([], 0.0), ([5], 5.0), ([1, 2, 6], 3.0)],
)
def test_average(values: list[int], expected: float) -> None:
    assert get_average(values) == expected
