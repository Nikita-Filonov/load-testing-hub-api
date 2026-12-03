from apps.shared.schema.metrics.base import MetricsSchema
from core.metrics import MetricsFields


def map_metrics(metrics: MetricsSchema) -> MetricsFields:
    return MetricsFields(
        min_response_time=metrics.min_response_time,
        max_response_time=metrics.max_response_time,
        median_response_time=metrics.median_response_time,
        average_response_time=metrics.average_response_time,
        number_of_requests=metrics.number_of_requests,
        number_of_failures=metrics.number_of_failures,
        requests_per_second=metrics.requests_per_second,
        failures_per_second=metrics.failures_per_second,
        response_time_percentile_50=metrics.response_time_percentile_50,
        response_time_percentile_60=metrics.response_time_percentile_60,
        response_time_percentile_70=metrics.response_time_percentile_70,
        response_time_percentile_80=metrics.response_time_percentile_80,
        response_time_percentile_90=metrics.response_time_percentile_90,
        response_time_percentile_95=metrics.response_time_percentile_95,
        response_time_percentile_99=metrics.response_time_percentile_99,
        response_time_percentile_100=metrics.response_time_percentile_100,
    )
