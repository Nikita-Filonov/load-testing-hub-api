from collections.abc import Sequence

from apps.results.schema.results_history.base import (
    GetResultsHistoryResponse,
    ResultsHistory,
)
from apps.shared.mappers.metrics import map_metrics
from core.results.history import HistorySample
from infrastructure.postgres.models import (
    LoadTestResultsHistoryModel,
    MethodResultsHistoryModel,
)


def map_history_sample(result: ResultsHistory) -> HistorySample:
    return HistorySample(
        datetime=result.datetime,
        number_of_users=result.number_of_users,
        average_content_length=result.average_content_length,
        **map_metrics(result),
    )


def map_results_history(
    results: Sequence[LoadTestResultsHistoryModel | MethodResultsHistoryModel],
) -> GetResultsHistoryResponse:
    return GetResultsHistoryResponse(
        results=[ResultsHistory.model_validate(result) for result in results]
    )
