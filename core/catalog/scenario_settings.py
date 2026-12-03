from typing import NotRequired, TypedDict

from core.metrics import ContentLengthFields, MetricsFields, NumberOfUsersFields


class ScenarioResultTargets(MetricsFields, NumberOfUsersFields):
    pass


class ScenarioMethodTargets(MetricsFields, ContentLengthFields):
    method: str
    protocol: NotRequired[str]


class ScenarioSettingsPatch(TypedDict, total=False):
    result_settings: ScenarioResultTargets | None
    methods_settings: list[ScenarioMethodTargets] | None
