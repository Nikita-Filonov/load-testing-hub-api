from typing import TypedDict

from core.metrics import ContentLengthFields, MetricsFields, NumberOfUsersFields


class CompareSettingsWeights(MetricsFields, ContentLengthFields, NumberOfUsersFields):
    pass


class CompareSettingsThresholds(TypedDict):
    compare_with_average: float
    compare_with_previous: float
    compare_result_with_results: float
    compare_result_with_averages: float
    compare_result_with_scenario: float
    compare_method_with_scenario: float
    compare_averages_with_scenario: float


class CompareSettingsPatch(TypedDict, total=False):
    weights: CompareSettingsWeights | None
    highlight_threshold: CompareSettingsThresholds | None
