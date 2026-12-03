from typing import Generic, TypeVar

from pydantic import BaseModel

from apps.shared.schema.database import DatabaseSchema
from apps.shared.schema.datetime import DatetimeSchema
from apps.shared.schema.metrics.number_of_requests import NumberOfRequestsSchema
from apps.shared.schema.metrics.number_of_users import NumberOfUsersSchema
from apps.shared.schema.metrics.requests_per_second import RequestsPerSecondSchema
from apps.shared.schema.metrics.response_times import ResponseTimesSchema

T = TypeVar("T", bound=BaseModel)


class CompareResultHistory(DatetimeSchema, DatabaseSchema, Generic[T]):
    metrics: T


class CompareResultsHistory(BaseModel, Generic[T]):
    title: str
    results: list[CompareResultHistory[T]]


class GetCompareResultsHistoryResponse(BaseModel, Generic[T]):
    compares: list[CompareResultsHistory[T]]


class GetCompareResultsHistoryResponseTimesResponse(
    GetCompareResultsHistoryResponse[ResponseTimesSchema]
): ...


class GetCompareResultsHistoryNumberOfUsersResponse(
    GetCompareResultsHistoryResponse[NumberOfUsersSchema]
): ...


class GetCompareResultsHistoryNumberOfRequestsResponse(
    GetCompareResultsHistoryResponse[NumberOfRequestsSchema]
): ...


class GetCompareResultsHistoryRequestsPerSecondResponse(
    GetCompareResultsHistoryResponse[RequestsPerSecondSchema]
): ...
