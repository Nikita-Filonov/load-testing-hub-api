from apps.results.schema.method_results.results import CreateMethodResult
from apps.shared.mappers.metrics import map_metrics
from core.results.fields import NewMethodResult


def map_new_method_result(result: CreateMethodResult) -> NewMethodResult:
    return NewMethodResult(
        method=result.method,
        protocol=result.protocol.value,
        service_id=result.service_id,
        scenario_id=result.scenario_id,
        average_content_length=result.average_content_length,
        **map_metrics(result),
    )
