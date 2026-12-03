from types import SimpleNamespace

import pytest

from services.comparisons.scenarios import ScenarioComparisonService
from tests.fixtures.domain import END, START, Record, metric_values
from tools.protocols import ProtocolType


@pytest.mark.parametrize(
    ("method", "protocol", "expected_rate"),
    [
        ("checkout", ProtocolType.HTTP, 60),
        ("checkout", ProtocolType.GRPC, 140),
        ("legacy", ProtocolType.GRPC, 90),
        ("legacy", ProtocolType.HTTP, 0),
        ("unknown", ProtocolType.HTTP, 0),
    ],
)
async def test_scenario_method_target(
    method: str,
    protocol: ProtocolType,
    expected_rate: int,
    scenario_comparison_service: ScenarioComparisonService,
    scenario_settings_record: Record,
    method_results_repository: SimpleNamespace,
) -> None:
    scenario_settings_record.methods_settings = [
        {
            **metric_values(requests_per_second=60),
            "method": "checkout",
            "protocol": "http",
        },
        {
            **metric_values(requests_per_second=140),
            "method": "checkout",
            "protocol": "grpc",
        },
        {
            **metric_values(requests_per_second=200),
            "method": "checkout",
            "protocol": "grpc",
        },
        {**metric_values(requests_per_second=90), "method": "legacy"},
    ]
    method_results_repository.get_averages.return_value = None

    comparison = await scenario_comparison_service.method(
        method=method,
        protocol=protocol,
        service_id=7,
        scenario_id=12,
        start_datetime=START,
        end_datetime=END,
    )

    assert comparison.requests_per_second.expected == expected_rate
    if expected_rate == 0:
        assert all(
            getattr(comparison, key.value).expected == 0
            for key in comparison.get_metric_keys()
        )
