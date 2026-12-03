from apps.results.schema.results_history.base import ResultsHistory
from apps.shared.mappers.metrics import map_metrics
from core.results.history import HistorySample


def map_history_sample(result: ResultsHistory) -> HistorySample:
    return HistorySample(
        datetime=result.datetime,
        number_of_users=result.number_of_users,
        average_content_length=result.average_content_length,
        **map_metrics(result),
    )
