import pytest

from infrastructure.postgres.models import LoadTestResultsHistoryModel
from services.comparisons.history import HistorySeries, align_history
from tests.fixtures.domain import START


@pytest.mark.parametrize(
    ("lengths", "shortest"),
    [([], 0), ([3], 3), ([5, 3, 4], 3), ([3, 0], 0)],
)
def test_history_comparison_aligns_to_shortest_series_without_changing_inputs(
    lengths: list[int],
    shortest: int,
) -> None:
    series = [
        HistorySeries(
            title=f"Run {index}",
            results=[
                LoadTestResultsHistoryModel(datetime=START, number_of_users=count)
                for count in range(length)
            ],
        )
        for index, length in enumerate(lengths)
    ]

    result = align_history(series)

    assert [row.title for row in result] == [row.title for row in series]
    assert [[point.number_of_users for point in row.results] for row in result] == [
        list(range(shortest)) for _ in lengths
    ]
    assert [len(row.results) for row in series] == lengths
