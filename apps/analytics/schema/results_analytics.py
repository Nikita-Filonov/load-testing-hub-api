from datetime import datetime

from pydantic import Field

from tools.schema.query import QuerySchema


class GetResultsAnalyticsQuery(QuerySchema):
    service_id: int = Field(alias="serviceId")
    scenario_id: int | None = Field(alias="scenarioId", default=None)
    end_datetime: datetime = Field(alias="endDatetime")
    start_datetime: datetime = Field(alias="startDatetime")
