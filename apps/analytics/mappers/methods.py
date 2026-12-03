from apps.analytics.schema.methods_analytics import (
    MethodsNumberOfRequestsAnalytics,
    MethodsRequestsPerSecondAnalytics,
    MethodsResponseTimesAnalytics,
)
from infrastructure.postgres.models import MethodResultsModel
from infrastructure.postgres.repositories.method_results import MethodResultsAverages


def map_method_request_counts(
    result: MethodResultsModel, average: MethodResultsAverages
) -> MethodsNumberOfRequestsAnalytics:
    return MethodsNumberOfRequestsAnalytics(
        method=result.method,
        protocol=result.protocol,
        number_of_requests=average.number_of_requests,
        number_of_failures=average.number_of_failures,
    )


def map_method_requests_per_second(
    result: MethodResultsModel, average: MethodResultsAverages
) -> MethodsRequestsPerSecondAnalytics:
    return MethodsRequestsPerSecondAnalytics(
        method=result.method,
        protocol=result.protocol,
        requests_per_second=average.requests_per_second,
        failures_per_second=average.failures_per_second,
    )


def map_method_response_times(
    result: MethodResultsModel, average: MethodResultsAverages
) -> MethodsResponseTimesAnalytics:
    return MethodsResponseTimesAnalytics(
        method=result.method,
        protocol=result.protocol,
        max_response_time=average.max_response_time,
        min_response_time=average.min_response_time,
        median_response_time=average.median_response_time,
        average_response_time=average.average_response_time,
    )
