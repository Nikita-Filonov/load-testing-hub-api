from datetime import datetime

from pydantic import BaseModel, Field

from services.comparisons.compare import LoadTestResultCompare, MethodResultCompare
from tools.schema.database import DatabaseSchema
from tools.schema.query import QuerySchema


class CompareResultWithAverages(DatabaseSchema):
    method_result_compares: list[MethodResultCompare] = Field(
        alias="methodResultCompares"
    )
    load_test_result_compare: LoadTestResultCompare = Field(
        alias="loadTestResultCompare"
    )


class GetCompareResultWithAveragesQuery(QuerySchema):
    scenario_id: int | None = Field(alias="scenarioId", default=None)
    end_datetime: datetime = Field(alias="endDatetime")
    start_datetime: datetime = Field(alias="startDatetime")
    load_test_result_id: int = Field(alias="loadTestResultId")


class GetCompareResultWithAveragesResponse(BaseModel):
    compare: CompareResultWithAverages
