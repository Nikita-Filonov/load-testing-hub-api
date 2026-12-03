from pydantic import BaseModel

from apps.shared.schema.datetime import DatetimeSchema
from apps.shared.schema.metrics.number_of_requests import NumberOfRequestsSchema


class NumberOfRequestsAnalytics(DatetimeSchema, NumberOfRequestsSchema): ...


class GetNumberOfRequestsAnalyticsResponse(BaseModel):
    analytics: list[NumberOfRequestsAnalytics]
