from datetime import datetime

from pydantic import BaseModel, Field

from tools.protocols import ProtocolType
from tools.schema.database import DatabaseSchema
from tools.schema.metrics.content_length import ContentLengthSchema
from tools.schema.metrics.number_of_requests import NumberOfRequestsSchema
from tools.schema.metrics.percentiles import PercentilesSchema
from tools.schema.metrics.requests_per_second import RequestsPerSecondSchema
from tools.schema.metrics.response_times import ResponseTimesSchema
from tools.schema.query import QuerySchema


class ShortMethod(DatabaseSchema):
    method: str
    protocol: ProtocolType


class Method(
    ShortMethod,
    ResponseTimesSchema,
    NumberOfRequestsSchema,
    RequestsPerSecondSchema,
): ...


class MethodDetails(Method, PercentilesSchema, ContentLengthSchema): ...


class GetMethodsQuery(QuerySchema):
    method: str | None = None
    protocol: ProtocolType | None = None
    service_id: int = Field(alias="serviceId")
    scenario_id: int | None = Field(alias="scenarioId", default=None)
    end_datetime: datetime = Field(alias="endDatetime")
    start_datetime: datetime = Field(alias="startDatetime")


class GetMethodsResponse(BaseModel):
    methods: list[Method]


class GetMethodDetailsQuery(QuerySchema):
    method: str
    protocol: ProtocolType
    service_id: int = Field(alias="serviceId")
    scenario_id: int | None = Field(alias="scenarioId", default=None)
    end_datetime: datetime = Field(alias="endDatetime")
    start_datetime: datetime = Field(alias="startDatetime")


class GetMethodDetailsResponse(BaseModel):
    details: MethodDetails


class GetShortMethodsQuery(QuerySchema):
    service_id: int = Field(alias="serviceId")
    scenario_id: int | None = Field(alias="scenarioId", default=None)


class GetShortMethodsResponse(BaseModel):
    methods: list[ShortMethod]
