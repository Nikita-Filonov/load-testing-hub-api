from pydantic import BaseModel, Field

from apps.compares.schema.compare import MethodResultCompare
from apps.methods.schema.methods.schema import GetMethodDetailsQuery


class GetCompareMethodWithScenarioQuery(GetMethodDetailsQuery):
    scenario_id: int = Field(alias="scenarioId")


class GetCompareMethodWithScenarioResponse(BaseModel):
    compare: MethodResultCompare
