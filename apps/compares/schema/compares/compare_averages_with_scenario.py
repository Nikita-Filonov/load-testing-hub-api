from datetime import datetime

from pydantic import BaseModel, Field

from services.comparisons.compare import LoadTestResultCompare
from tools.schema.query import QuerySchema


class GetCompareAveragesWithScenarioQuery(QuerySchema):
    service_id: int = Field(alias="serviceId")
    scenario_id: int = Field(alias="scenarioId")
    end_datetime: datetime = Field(alias="endDatetime")
    start_datetime: datetime = Field(alias="startDatetime")


class GetCompareAveragesWithScenarioResponse(BaseModel):
    compare: LoadTestResultCompare
