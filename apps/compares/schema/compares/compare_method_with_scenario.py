from pydantic import BaseModel, Field

from apps.methods.schema.methods.schema import GetMethodDetailsQuery
from services.comparisons.compare import MethodResultCompare


class GetCompareMethodWithScenarioQuery(GetMethodDetailsQuery):
    scenario_id: int = Field(alias="scenarioId")


class GetCompareMethodWithScenarioResponse(BaseModel):
    compare: MethodResultCompare
