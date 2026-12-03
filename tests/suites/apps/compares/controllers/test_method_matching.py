from collections.abc import Callable

from apps.compares.controllers.compares.compare_result_with_results.compares import (
    get_single_compare_result_with_results,
)
from apps.compares.controllers.compares.compare_result_with_results.summary import (
    get_compare_result_with_results_average_summary,
)
from apps.compares.schema.compare_settings import CompareSettings
from tests.fixtures.domain import Record


def test_shared_method_keeps_its_reference_after_an_earlier_method_disappears(
    record_factory: Callable[..., Record],
    load_result_record: Record,
    comparison_settings: CompareSettings,
) -> None:
    checkout = record_factory(
        method="GET /checkout", protocol="http", requests_per_second=110
    )
    refund = record_factory(
        method="POST /refund", protocol="http", requests_per_second=200
    )
    reference_refund = record_factory(
        method="POST /refund", protocol="http", requests_per_second=60
    )

    comparison = get_single_compare_result_with_results(
        settings=comparison_settings,
        method_results=[checkout, refund],
        load_test_result=load_result_record,
        compare_with_method_results=[reference_refund],
        compare_with_load_test_result=load_result_record,
    )

    matched = {
        method.method: method.requests_per_second.expected
        for method in comparison.method_result_compares
    }
    assert matched == {"POST /refund": 60}


def test_run_comparison_pairs_each_duplicate_with_one_reference(
    record_factory: Callable[..., Record],
    load_result_record: Record,
    comparison_settings: CompareSettings,
) -> None:
    actual = [
        record_factory(method="checkout", protocol="http", requests_per_second=rate)
        for rate in (110, 120, 130)
    ]
    references = [
        record_factory(method="checkout", protocol=protocol, requests_per_second=rate)
        for protocol, rate in (("grpc", 140), ("http", 60), ("http", 80))
    ]

    comparison = get_single_compare_result_with_results(
        settings=comparison_settings,
        method_results=actual,
        load_test_result=load_result_record,
        compare_with_method_results=references,
        compare_with_load_test_result=load_result_record,
    )

    assert [
        (row.requests_per_second.actual, row.requests_per_second.expected)
        for row in comparison.method_result_compares
    ] == [(110, 60), (120, 80)]


def test_method_summary_uses_only_references_with_the_same_protocol(
    record_factory: Callable[..., Record],
    load_result_record: Record,
    comparison_settings: CompareSettings,
) -> None:
    http_method = record_factory(
        method="checkout", protocol="http", requests_per_second=100
    )
    grpc_method = record_factory(
        method="checkout", protocol="grpc", requests_per_second=100
    )
    references = [
        (
            http_method,
            record_factory(method="checkout", protocol="http", requests_per_second=60),
        ),
        (
            grpc_method,
            record_factory(method="checkout", protocol="grpc", requests_per_second=140),
        ),
    ]
    comparisons = [
        get_single_compare_result_with_results(
            settings=comparison_settings,
            method_results=[current],
            load_test_result=load_result_record,
            compare_with_method_results=[reference],
            compare_with_load_test_result=load_result_record,
        )
        for current, reference in references
    ]
    summary = get_compare_result_with_results_average_summary(
        compares=comparisons,
        settings=comparison_settings,
        method_results=[http_method, grpc_method],
        load_test_result=load_result_record,
    )

    expected = {
        method.protocol.value: method.requests_per_second.expected
        for method in summary.method_result_compares
    }
    assert expected == {"http": 60, "grpc": 140}
