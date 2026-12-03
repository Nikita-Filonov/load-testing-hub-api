from apps.services.schema.scenario_settings import (
    ScenarioMethodSettings,
    ScenarioResultSettings,
    UpdateScenarioSettingsRequest,
)
from apps.shared.mappers.metrics import map_metrics
from core.catalog.scenario_settings import (
    ScenarioMethodTargets,
    ScenarioResultTargets,
    ScenarioSettingsPatch,
)


def _map_result_targets(targets: ScenarioResultSettings) -> ScenarioResultTargets:
    return ScenarioResultTargets(
        number_of_users=targets.number_of_users, **map_metrics(targets)
    )


def _map_method_targets(targets: ScenarioMethodSettings) -> ScenarioMethodTargets:
    fields = ScenarioMethodTargets(
        method=targets.method,
        average_content_length=targets.average_content_length,
        **map_metrics(targets),
    )
    if "protocol" in targets.model_fields_set:
        fields["protocol"] = targets.protocol.value
    return fields


def map_scenario_settings_patch(
    request: UpdateScenarioSettingsRequest,
) -> ScenarioSettingsPatch:
    fields: ScenarioSettingsPatch = {}
    if "result_settings" in request.model_fields_set:
        fields["result_settings"] = (
            _map_result_targets(request.result_settings)
            if request.result_settings is not None
            else None
        )
    if "methods_settings" in request.model_fields_set:
        fields["methods_settings"] = (
            [_map_method_targets(setting) for setting in request.methods_settings]
            if request.methods_settings is not None
            else None
        )
    return fields
