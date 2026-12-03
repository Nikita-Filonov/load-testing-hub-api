from apps.shared.schema.metrics.number_of_requests import NumberOfRequestsSchema
from apps.shared.schema.metrics.percentiles import PercentilesSchema
from apps.shared.schema.metrics.requests_per_second import RequestsPerSecondSchema
from apps.shared.schema.metrics.response_times import ResponseTimesSchema
from core.metrics import MetricsFields


class MetricsSchema(
    PercentilesSchema,
    ResponseTimesSchema,
    NumberOfRequestsSchema,
    RequestsPerSecondSchema,
):
    def to_metrics(self) -> MetricsFields:
        return MetricsFields(
            min_response_time=self.min_response_time,
            max_response_time=self.max_response_time,
            median_response_time=self.median_response_time,
            average_response_time=self.average_response_time,
            number_of_requests=self.number_of_requests,
            number_of_failures=self.number_of_failures,
            requests_per_second=self.requests_per_second,
            failures_per_second=self.failures_per_second,
            response_time_percentile_50=self.response_time_percentile_50,
            response_time_percentile_60=self.response_time_percentile_60,
            response_time_percentile_70=self.response_time_percentile_70,
            response_time_percentile_80=self.response_time_percentile_80,
            response_time_percentile_90=self.response_time_percentile_90,
            response_time_percentile_95=self.response_time_percentile_95,
            response_time_percentile_99=self.response_time_percentile_99,
            response_time_percentile_100=self.response_time_percentile_100,
        )
