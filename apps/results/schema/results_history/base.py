from pydantic import BaseModel

from apps.shared.schema.datetime import DatetimeSchema
from apps.shared.schema.metrics.base import MetricsSchema
from apps.shared.schema.metrics.content_length import ContentLengthSchema
from apps.shared.schema.metrics.number_of_users import NumberOfUsersSchema


class ResultsHistory(
    DatetimeSchema, MetricsSchema, ContentLengthSchema, NumberOfUsersSchema
):
    pass


class GetResultsHistoryResponse(BaseModel):
    results: list[ResultsHistory]


class CreateResultsHistoryRequest(BaseModel):
    results: list[ResultsHistory]
