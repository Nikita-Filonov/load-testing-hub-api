import pytest

from infrastructure.postgres.models.scenario_settings import ScenarioSettingsModel
from tests.fixtures.domain import metric_values


def test_unknown_method_uses_neutral_scenario_targets() -> None:
    settings = ScenarioSettingsModel(
        methods_settings=[
            {
                **metric_values(requests_per_second=60),
                "method": "GET /checkout",
                "protocol": "http",
            }
        ]
    )

    target = settings.get_method_settings_or_default(
        method="POST /refund", protocol="http"
    )

    assert target["requests_per_second"] == target["average_response_time"] == 0


def test_scenario_target_is_selected_by_method_and_protocol() -> None:
    settings = ScenarioSettingsModel(
        methods_settings=[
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
        ]
    )

    target = settings.get_method_settings_or_default(method="checkout", protocol="grpc")

    assert (target["protocol"], target["requests_per_second"]) == ("grpc", 140)


@pytest.mark.parametrize(("protocol", "rate"), [("grpc", 140), ("http", 0)])
def test_legacy_target_without_protocol_uses_the_grpc_default(
    protocol: str, rate: int
) -> None:
    settings = ScenarioSettingsModel(
        methods_settings=[
            {**metric_values(requests_per_second=140), "method": "checkout"}
        ]
    )

    target = settings.get_method_settings_or_default(
        method="checkout", protocol=protocol
    )

    assert target["requests_per_second"] == rate
