from pydantic import BaseModel

from tools.schema.datetime import DatetimeSchema
from tools.schema.metrics.response_times import ResponseTimesSchema


class ResponseTimesAnalytics(DatetimeSchema, ResponseTimesSchema):
    ...


class GetResponseTimesAnalyticsResponse(BaseModel):
    analytics: list[ResponseTimesAnalytics]
