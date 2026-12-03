from datetime import datetime

from pydantic import Field

from tools.protocols import ProtocolType
from tools.schema.query import QuerySchema


class GetMethodDetailsAnalyticsQuery(QuerySchema):
    method: str
    protocol: ProtocolType | None = None
    service_id: int = Field(alias="serviceId")
    scenario_id: int | None = Field(alias="scenarioId", default=None)
    end_datetime: datetime = Field(alias="endDatetime")
    start_datetime: datetime = Field(alias="startDatetime")
