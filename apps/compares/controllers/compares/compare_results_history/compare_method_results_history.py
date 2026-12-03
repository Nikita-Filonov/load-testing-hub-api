from apps.compares.controllers.compares.compare_results_history.base import (
    build_history_response,
)
from apps.compares.schema.compares.compare_results_history.base import (
    CompareResultHistory,
    GetCompareResultsHistoryResponse,
)
from apps.compares.schema.compares.compare_results_history.compare_method_results_history import (
    GetCompareMethodResultsHistoryQuery,
)
from apps.shared.schema.metrics.number_of_requests import NumberOfRequestsSchema
from apps.shared.schema.metrics.number_of_users import NumberOfUsersSchema
from apps.shared.schema.metrics.requests_per_second import RequestsPerSecondSchema
from apps.shared.schema.metrics.response_times import ResponseTimesSchema
from services.comparisons.history import ComparisonHistoryService


async def get_compare_method_results_history_response_times(
    query: GetCompareMethodResultsHistoryQuery,
    service: ComparisonHistoryService,
) -> GetCompareResultsHistoryResponse[ResponseTimesSchema]:
    series = await service.methods(
        load_test_result_id=query.load_test_result_id,
        method=query.method,
        protocol=query.protocol,
        reference_ids=query.compare_with_load_test_results,
    )
    return build_history_response(
        series=series, result_type=CompareResultHistory[ResponseTimesSchema]
    )


async def get_compare_method_results_history_number_of_users(
    query: GetCompareMethodResultsHistoryQuery,
    service: ComparisonHistoryService,
) -> GetCompareResultsHistoryResponse[NumberOfUsersSchema]:
    series = await service.methods(
        load_test_result_id=query.load_test_result_id,
        method=query.method,
        protocol=query.protocol,
        reference_ids=query.compare_with_load_test_results,
    )
    return build_history_response(
        series=series, result_type=CompareResultHistory[NumberOfUsersSchema]
    )


async def get_compare_method_results_history_number_of_requests(
    query: GetCompareMethodResultsHistoryQuery,
    service: ComparisonHistoryService,
) -> GetCompareResultsHistoryResponse[NumberOfRequestsSchema]:
    series = await service.methods(
        load_test_result_id=query.load_test_result_id,
        method=query.method,
        protocol=query.protocol,
        reference_ids=query.compare_with_load_test_results,
    )
    return build_history_response(
        series=series, result_type=CompareResultHistory[NumberOfRequestsSchema]
    )


async def get_compare_method_results_history_requests_per_second(
    query: GetCompareMethodResultsHistoryQuery,
    service: ComparisonHistoryService,
) -> GetCompareResultsHistoryResponse[RequestsPerSecondSchema]:
    series = await service.methods(
        load_test_result_id=query.load_test_result_id,
        method=query.method,
        protocol=query.protocol,
        reference_ids=query.compare_with_load_test_results,
    )
    return build_history_response(
        series=series, result_type=CompareResultHistory[RequestsPerSecondSchema]
    )
