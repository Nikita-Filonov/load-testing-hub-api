from pydantic import BaseModel

from apps.shared.schema.datetime import DatetimeSchema
from apps.shared.schema.metrics.base import MetricsSchema
from apps.shared.schema.metrics.content_length import ContentLengthSchema
from apps.shared.schema.metrics.number_of_users import NumberOfUsersSchema
from core.results.history import HistorySample


class ResultsHistory(
    DatetimeSchema, MetricsSchema, ContentLengthSchema, NumberOfUsersSchema
):
    def to_sample(self) -> HistorySample:
        return HistorySample(
            datetime=self.datetime,
            number_of_users=self.number_of_users,
            average_content_length=self.average_content_length,
            **self.to_metrics(),
        )


class GetResultsHistoryResponse(BaseModel):
    results: list[ResultsHistory]


class CreateResultsHistoryRequest(BaseModel):
    results: list[ResultsHistory]
