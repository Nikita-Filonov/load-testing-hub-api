from datetime import datetime

from pydantic import BaseModel, Field

from apps.shared.schema.database import DatabaseSchema
from apps.shared.schema.metrics.content_length import ContentLengthSchema
from apps.shared.schema.metrics.number_of_requests import NumberOfRequestsSchema
from apps.shared.schema.metrics.percentiles import PercentilesSchema
from apps.shared.schema.metrics.requests_per_second import RequestsPerSecondSchema
from apps.shared.schema.metrics.response_times import ResponseTimesSchema
from apps.shared.schema.query import QuerySchema
from core.protocols import ProtocolType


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
