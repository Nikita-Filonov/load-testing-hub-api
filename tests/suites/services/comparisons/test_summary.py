from collections.abc import Callable

import pytest

from services.comparisons.configuration import CompareSettings
from services.comparisons.runs import compare_run_with_reference
from services.comparisons.summary import summarize_run_comparisons
from tests.fixtures.domain import Record


@pytest.mark.parametrize(
    ("reference_rates", "expected"),
    [([], 0.0), ([5], 5.0), ([1, 2, 6], 3.0), ([0, 1.5, 2], 1.17), ([-3.5, 2], -0.75)],
)
def test_summary_averages_reference_request_rates(
    reference_rates: list[float],
    expected: float,
    record_factory: Callable[..., Record],
    load_result_record: Record,
    comparison_settings: CompareSettings,
) -> None:
    comparisons = [
        compare_run_with_reference(
            settings=comparison_settings,
            load_test_result=load_result_record,
            compare_with_load_test_result=record_factory(requests_per_second=rate),
            method_results=[],
            compare_with_method_results=[],
        )
        for rate in reference_rates
    ]

    summary = summarize_run_comparisons(
        compares=comparisons,
        settings=comparison_settings,
        load_test_result=load_result_record,
        method_results=[],
    )

    assert summary.load_test_result_compare.requests_per_second.expected == expected
