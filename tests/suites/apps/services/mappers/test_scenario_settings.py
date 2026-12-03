from apps.services.mappers.scenario_settings import map_scenario_settings_patch
from apps.services.schema.scenario_settings import UpdateScenarioSettingsRequest
from tests.fixtures.domain import metric_values


def test_scenario_settings_patch_preserves_explicit_and_default_protocols() -> None:
    method = {**metric_values(), "method": "get_report"}
    request = UpdateScenarioSettingsRequest.model_validate(
        {"methodsSettings": [method, {**method, "protocol": "grpc"}]}
    )

    patch = map_scenario_settings_patch(request)

    assert "result_settings" not in patch
    methods = patch["methods_settings"]
    assert methods is not None
    without_protocol, with_protocol = methods
    assert "protocol" not in without_protocol
    assert with_protocol["protocol"] == "grpc"
