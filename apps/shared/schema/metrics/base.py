from apps.shared.schema.metrics.number_of_requests import NumberOfRequestsSchema
from apps.shared.schema.metrics.percentiles import PercentilesSchema
from apps.shared.schema.metrics.requests_per_second import RequestsPerSecondSchema
from apps.shared.schema.metrics.response_times import ResponseTimesSchema


class MetricsSchema(
    PercentilesSchema,
    ResponseTimesSchema,
    NumberOfRequestsSchema,
    RequestsPerSecondSchema,
):
    pass
