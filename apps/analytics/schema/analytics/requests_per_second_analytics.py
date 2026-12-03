from pydantic import BaseModel

from apps.shared.schema.datetime import DatetimeSchema
from apps.shared.schema.metrics.requests_per_second import RequestsPerSecondSchema


class RequestsPerSecondAnalytics(DatetimeSchema, RequestsPerSecondSchema): ...


class GetRequestsPerSecondAnalyticsResponse(BaseModel):
    analytics: list[RequestsPerSecondAnalytics]
