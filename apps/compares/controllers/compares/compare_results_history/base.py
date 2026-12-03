from collections.abc import Sequence
from typing import TypeVar

from pydantic import BaseModel

from apps.compares.schema.compares.compare_results_history.base import (
    CompareResultHistory,
    CompareResultsHistory,
    GetCompareResultsHistoryResponse,
)
from services.comparisons.history import HistorySeries

T = TypeVar("T", bound=BaseModel)


def build_history_response(
    series: Sequence[HistorySeries],
    result_type: type[CompareResultHistory[T]],
) -> GetCompareResultsHistoryResponse[T]:
    compares = [
        CompareResultsHistory[T](
            title=item.title,
            results=[
                result_type(metrics=result.to_dict(), datetime=result.datetime)
                for result in item.results
            ],
        )
        for item in series
    ]
    return GetCompareResultsHistoryResponse[T](compares=compares)
