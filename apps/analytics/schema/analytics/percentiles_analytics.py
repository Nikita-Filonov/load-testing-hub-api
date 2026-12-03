from pydantic import BaseModel

from apps.shared.schema.datetime import DatetimeSchema
from apps.shared.schema.metrics.percentiles import PercentilesSchema


class PercentilesAnalytics(DatetimeSchema, PercentilesSchema): ...


class GetPercentilesAnalyticsResponse(BaseModel):
    analytics: list[PercentilesAnalytics]
