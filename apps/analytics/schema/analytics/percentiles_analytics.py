from pydantic import BaseModel

from tools.schema.datetime import DatetimeSchema
from tools.schema.metrics.percentiles import PercentilesSchema


class PercentilesAnalytics(DatetimeSchema, PercentilesSchema):
    ...


class GetPercentilesAnalyticsResponse(BaseModel):
    analytics: list[PercentilesAnalytics]
