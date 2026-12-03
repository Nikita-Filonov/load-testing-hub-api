from pydantic import BaseModel

from apps.shared.schema.datetime import DatetimeSchema
from apps.shared.schema.metrics.response_times import ResponseTimesSchema


class ResponseTimesAnalytics(DatetimeSchema, ResponseTimesSchema): ...


class GetResponseTimesAnalyticsResponse(BaseModel):
    analytics: list[ResponseTimesAnalytics]
