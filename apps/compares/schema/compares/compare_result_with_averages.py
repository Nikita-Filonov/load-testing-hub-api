from datetime import datetime

from pydantic import BaseModel, Field

from apps.compares.schema.compare import LoadTestResultCompare, MethodResultCompare
from apps.shared.schema.database import DatabaseSchema
from apps.shared.schema.query import QuerySchema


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
