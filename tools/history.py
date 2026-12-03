from datetime import datetime
from typing import TypedDict


class HistorySample(TypedDict):
    datetime: datetime
    number_of_users: float
    number_of_requests: float
    number_of_failures: float
    requests_per_second: float
    failures_per_second: float
    min_response_time: float
    max_response_time: float
    median_response_time: float
    average_response_time: float
    average_content_length: float
    response_time_percentile_50: float
    response_time_percentile_60: float
    response_time_percentile_70: float
    response_time_percentile_80: float
    response_time_percentile_90: float
    response_time_percentile_95: float
    response_time_percentile_99: float
    response_time_percentile_100: float
