from pydantic import BaseModel

from tools.schema.datetime import DatetimeSchema
from tools.schema.metrics.number_of_requests import NumberOfRequestsSchema


class NumberOfRequestsAnalytics(DatetimeSchema, NumberOfRequestsSchema):
    ...


class GetNumberOfRequestsAnalyticsResponse(BaseModel):
    analytics: list[NumberOfRequestsAnalytics]
