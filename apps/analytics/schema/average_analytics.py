from pydantic import BaseModel

from tools.schema.metrics.base import MetricsSchema
from tools.schema.metrics.number_of_users import NumberOfUsersSchema


class AverageAnalytics(MetricsSchema, NumberOfUsersSchema):
    ...


class GetAverageAnalyticsResponse(BaseModel):
    analytics: AverageAnalytics
