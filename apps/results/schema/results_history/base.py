from pydantic import BaseModel

from tools.history import HistorySample
from tools.schema.datetime import DatetimeSchema
from tools.schema.metrics.base import MetricsSchema
from tools.schema.metrics.content_length import ContentLengthSchema
from tools.schema.metrics.number_of_users import NumberOfUsersSchema


class ResultsHistory(
    DatetimeSchema, MetricsSchema, ContentLengthSchema, NumberOfUsersSchema
):
    def to_sample(self) -> HistorySample:
        return HistorySample(
            datetime=self.datetime,
            number_of_users=self.number_of_users,
            number_of_requests=self.number_of_requests,
            number_of_failures=self.number_of_failures,
            requests_per_second=self.requests_per_second,
            failures_per_second=self.failures_per_second,
            min_response_time=self.min_response_time,
            max_response_time=self.max_response_time,
            median_response_time=self.median_response_time,
            average_response_time=self.average_response_time,
            average_content_length=self.average_content_length,
            response_time_percentile_50=self.response_time_percentile_50,
            response_time_percentile_60=self.response_time_percentile_60,
            response_time_percentile_70=self.response_time_percentile_70,
            response_time_percentile_80=self.response_time_percentile_80,
            response_time_percentile_90=self.response_time_percentile_90,
            response_time_percentile_95=self.response_time_percentile_95,
            response_time_percentile_99=self.response_time_percentile_99,
            response_time_percentile_100=self.response_time_percentile_100,
        )


class GetResultsHistoryResponse(BaseModel):
    results: list[ResultsHistory]


class CreateResultsHistoryRequest(BaseModel):
    results: list[ResultsHistory]
