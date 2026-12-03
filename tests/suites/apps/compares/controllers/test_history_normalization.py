import pytest

from apps.compares.controllers.compares.compare_results_history.base import (
    normalize_compare_results_history,
)
from apps.compares.schema.compares.compare_results_history.base import (
    CompareResultHistory,
    CompareResultsHistory,
)
from tests.fixtures.domain import START
from utils.schema.metrics.number_of_users import NumberOfUsersSchema


@pytest.mark.parametrize(
    ("lengths", "expected_length"),
    [
        ([3], 3),
        ([5, 3, 4], 3),
        ([3, 0], 0),
    ],
)
def test_history_comparison_preserves_series_and_truncates_to_the_shortest(
    lengths: list[int], expected_length: int
) -> None:
    series = [
        CompareResultsHistory[NumberOfUsersSchema](
            title=f"Run {index}",
            results=[
                CompareResultHistory[NumberOfUsersSchema](
                    datetime=START, metrics=NumberOfUsersSchema(number_of_users=count)
                )
                for count in range(length)
            ],
        )
        for index, length in enumerate(lengths)
    ]

    result = normalize_compare_results_history(series)

    assert [run.title for run in result] == [
        f"Run {index}" for index in range(len(lengths))
    ]
    assert [
        [point.metrics.number_of_users for point in run.results] for run in result
    ] == [list(range(expected_length)) for _ in lengths]
