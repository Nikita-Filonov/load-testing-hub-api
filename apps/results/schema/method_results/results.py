from pydantic import BaseModel, Field

from apps.results.schema.summary import MethodResultSummaryCompare
from apps.shared.schema.database import DatabaseSchema
from apps.shared.schema.metrics.base import MetricsSchema
from apps.shared.schema.metrics.content_length import ContentLengthSchema
from apps.shared.schema.query import QuerySchema
from core.protocols import ProtocolType


class ShortMethodResult(DatabaseSchema):
    id: int
    method: str


class MethodResult(ShortMethodResult, MetricsSchema, ContentLengthSchema):
    protocol: ProtocolType


class MethodResultDetails(MethodResult):
    compare: MethodResultSummaryCompare | None = None


class CreateMethodResult(MetricsSchema, ContentLengthSchema):
    method: str
    protocol: ProtocolType
    service_id: int = Field(alias="serviceId")
    scenario_id: int = Field(alias="scenarioId")


class GetMethodResultsQuery(QuerySchema):
    load_test_result_id: int = Field(alias="loadTestResultId")


class GetMethodResultDetailsQuery(QuerySchema):
    scenario_id: int | None = Field(alias="scenarioId", default=None)


class GetMethodResultsResponse(BaseModel):
    results: list[MethodResult]


class GetMethodResultDetailsResponse(BaseModel):
    details: MethodResultDetails


class CreateMethodResultsRequest(BaseModel):
    results: list[CreateMethodResult]
    load_test_result_id: int = Field(alias="loadTestResultId")


class CreateMethodResultsResponse(BaseModel):
    results: list[ShortMethodResult]
