from pydantic import BaseModel, Field

from apps.services.schema.scenarios import Scenario
from services.comparisons.compare import LoadTestResultCompare, MethodResultCompare
from tools.schema.database import DatabaseSchema
from tools.schema.query import QuerySchema


class CompareResultWithScenario(DatabaseSchema):
    scenario: Scenario
    method_result_compares: list[MethodResultCompare] = Field(
        alias="methodResultCompares"
    )
    load_test_result_compare: LoadTestResultCompare = Field(
        alias="loadTestResultCompare"
    )


class GetCompareResultWithScenarioQuery(QuerySchema):
    load_test_result_id: int = Field(alias="loadTestResultId")


class GetCompareResultWithScenarioResponse(BaseModel):
    compare: CompareResultWithScenario
