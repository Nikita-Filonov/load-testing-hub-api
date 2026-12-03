from enum import Enum
from typing import TypedDict


class MetricKey(Enum):
    NUMBER_OF_USERS = "number_of_users"
    MIN_RESPONSE_TIME = "min_response_time"
    MAX_RESPONSE_TIME = "max_response_time"
    NUMBER_OF_REQUESTS = "number_of_requests"
    NUMBER_OF_FAILURES = "number_of_failures"
    REQUESTS_PER_SECOND = "requests_per_second"
    FAILURES_PER_SECOND = "failures_per_second"
    MEDIAN_RESPONSE_TIME = "median_response_time"
    AVERAGE_RESPONSE_TIME = "average_response_time"
    AVERAGE_CONTENT_LENGTH = "average_content_length"
    RESPONSE_TIME_PERCENTILE_50 = "response_time_percentile_50"
    RESPONSE_TIME_PERCENTILE_60 = "response_time_percentile_60"
    RESPONSE_TIME_PERCENTILE_70 = "response_time_percentile_70"
    RESPONSE_TIME_PERCENTILE_80 = "response_time_percentile_80"
    RESPONSE_TIME_PERCENTILE_90 = "response_time_percentile_90"
    RESPONSE_TIME_PERCENTILE_95 = "response_time_percentile_95"
    RESPONSE_TIME_PERCENTILE_99 = "response_time_percentile_99"
    RESPONSE_TIME_PERCENTILE_100 = "response_time_percentile_100"


def normalize_metric(value: float | None) -> float:
    return float(round(value or 0, 2))


class NumberOfUsersFields(TypedDict):
    number_of_users: float


class NumberOfRequestsFields(TypedDict):
    number_of_requests: float
    number_of_failures: float


class RequestsPerSecondFields(TypedDict):
    requests_per_second: float
    failures_per_second: float


class ResponseTimesFields(TypedDict):
    min_response_time: float
    max_response_time: float
    median_response_time: float
    average_response_time: float


class PercentilesFields(TypedDict):
    response_time_percentile_50: float
    response_time_percentile_60: float
    response_time_percentile_70: float
    response_time_percentile_80: float
    response_time_percentile_90: float
    response_time_percentile_95: float
    response_time_percentile_99: float
    response_time_percentile_100: float


class ContentLengthFields(TypedDict):
    average_content_length: float


class MetricsFields(
    PercentilesFields,
    ResponseTimesFields,
    NumberOfRequestsFields,
    RequestsPerSecondFields,
):
    pass
