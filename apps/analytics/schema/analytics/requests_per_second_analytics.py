from pydantic import BaseModel

from tools.schema.datetime import DatetimeSchema
from tools.schema.metrics.requests_per_second import RequestsPerSecondSchema


class RequestsPerSecondAnalytics(DatetimeSchema, RequestsPerSecondSchema):
    ...


class GetRequestsPerSecondAnalyticsResponse(BaseModel):
    analytics: list[RequestsPerSecondAnalytics]
