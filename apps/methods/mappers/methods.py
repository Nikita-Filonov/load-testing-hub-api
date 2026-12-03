from apps.methods.schema.methods.schema import Method, MethodDetails
from core.protocols import ProtocolType
from infrastructure.postgres.models import MethodResultsModel
from infrastructure.postgres.repositories.method_results import MethodResultsAverages


def map_method(result: MethodResultsModel, average: MethodResultsAverages) -> Method:
    return Method(
        method=result.method,
        protocol=result.protocol,
        min_response_time=average.min_response_time,
        max_response_time=average.max_response_time,
        number_of_requests=average.number_of_requests,
        number_of_failures=average.number_of_failures,
        requests_per_second=average.requests_per_second,
        failures_per_second=average.failures_per_second,
        median_response_time=average.median_response_time,
        average_response_time=average.average_response_time,
    )


def map_method_details(
    *, method: str, protocol: ProtocolType, averages: MethodResultsAverages
) -> MethodDetails:
    return MethodDetails(
        method=method,
        protocol=protocol,
        max_response_time=averages.max_response_time,
        min_response_time=averages.min_response_time,
        number_of_requests=averages.number_of_requests,
        number_of_failures=averages.number_of_failures,
        requests_per_second=averages.requests_per_second,
        failures_per_second=averages.failures_per_second,
        median_response_time=averages.median_response_time,
        average_response_time=averages.average_response_time,
        average_content_length=averages.average_content_length,
        response_time_percentile_50=averages.response_time_percentile_50,
        response_time_percentile_60=averages.response_time_percentile_60,
        response_time_percentile_70=averages.response_time_percentile_70,
        response_time_percentile_80=averages.response_time_percentile_80,
        response_time_percentile_90=averages.response_time_percentile_90,
        response_time_percentile_95=averages.response_time_percentile_95,
        response_time_percentile_99=averages.response_time_percentile_99,
        response_time_percentile_100=averages.response_time_percentile_100,
    )
