from pydantic import BaseModel, ConfigDict, Field

from apps.compares.schema.compare import ComparisonScore
from core.protocols import ProtocolType


class LoadTestResultCompareSimple(ComparisonScore):
    pass


class MethodResultCompareSimple(ComparisonScore):
    method: str
    protocol: ProtocolType


class LoadTestResultSummaryCompare(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    previous_id: int | None = Field(default=None, alias="previousId")
    compare_with_average: LoadTestResultCompareSimple = Field(
        alias="compareWithAverage"
    )
    compare_with_previous: LoadTestResultCompareSimple = Field(
        alias="compareWithPrevious"
    )


class MethodResultSummaryCompare(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

    compare_with_average: MethodResultCompareSimple = Field(alias="compareWithAverage")
    compare_with_previous: MethodResultCompareSimple = Field(
        alias="compareWithPrevious"
    )
