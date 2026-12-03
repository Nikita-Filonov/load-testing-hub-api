from datetime import datetime

from pydantic import Field

from apps.shared.schema.query import QuerySchema
from core.protocols import ProtocolType


class GetMethodDetailsAnalyticsQuery(QuerySchema):
    method: str
    protocol: ProtocolType | None = None
    service_id: int = Field(alias="serviceId")
    scenario_id: int | None = Field(alias="scenarioId", default=None)
    end_datetime: datetime = Field(alias="endDatetime")
    start_datetime: datetime = Field(alias="startDatetime")
