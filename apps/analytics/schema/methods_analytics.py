from datetime import datetime

from pydantic import BaseModel, Field

from apps.shared.schema.metrics.number_of_requests import NumberOfRequestsSchema
from apps.shared.schema.metrics.requests_per_second import RequestsPerSecondSchema
from apps.shared.schema.metrics.response_times import ResponseTimesSchema
from apps.shared.schema.query import QuerySchema
from core.protocols import ProtocolType


class MethodsAnalytics(BaseModel):
    method: str
    protocol: ProtocolType


class MethodsResponseTimesAnalytics(MethodsAnalytics, ResponseTimesSchema): ...


class MethodsNumberOfRequestsAnalytics(MethodsAnalytics, NumberOfRequestsSchema): ...


class MethodsRequestsPerSecondAnalytics(MethodsAnalytics, RequestsPerSecondSchema): ...


class GetMethodsResponseTimesAnalyticsResponse(BaseModel):
    analytics: list[MethodsResponseTimesAnalytics]


class GetMethodsNumberOfRequestsAnalyticsResponse(BaseModel):
    analytics: list[MethodsNumberOfRequestsAnalytics]


class GetMethodsRequestsPerSecondAnalyticsResponse(BaseModel):
    analytics: list[MethodsRequestsPerSecondAnalytics]


class GetMethodsAnalyticsQuery(QuerySchema):
    service_id: int = Field(alias="serviceId")
    scenario_id: int | None = Field(alias="scenarioId", default=None)
    end_datetime: datetime = Field(alias="endDatetime")
    start_datetime: datetime = Field(alias="startDatetime")
