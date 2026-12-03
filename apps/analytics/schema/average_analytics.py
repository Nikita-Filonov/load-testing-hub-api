from pydantic import BaseModel

from apps.shared.schema.metrics.base import MetricsSchema
from apps.shared.schema.metrics.number_of_users import NumberOfUsersSchema


class AverageAnalytics(MetricsSchema, NumberOfUsersSchema): ...


class GetAverageAnalyticsResponse(BaseModel):
    analytics: AverageAnalytics
