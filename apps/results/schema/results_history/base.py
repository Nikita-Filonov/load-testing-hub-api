from pydantic import BaseModel

from tools.schema.datetime import DatetimeSchema
from tools.schema.metrics.base import MetricsSchema
from tools.schema.metrics.content_length import ContentLengthSchema
from tools.schema.metrics.number_of_users import NumberOfUsersSchema


class ResultsHistory(DatetimeSchema, MetricsSchema, ContentLengthSchema, NumberOfUsersSchema):
    ...


class GetResultsHistoryResponse(BaseModel):
    results: list[ResultsHistory]


class CreateResultsHistoryRequest(BaseModel):
    results: list[ResultsHistory]
