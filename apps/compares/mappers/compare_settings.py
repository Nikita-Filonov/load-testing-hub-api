from __future__ import annotations

from typing import TYPE_CHECKING

from apps.shared.mappers.metrics import map_metrics
from core.comparisons.fields import (
    CompareSettingsPatch,
    CompareSettingsThresholds,
)
from core.comparisons.fields import (
    CompareSettingsWeights as CompareWeightsFields,
)

if TYPE_CHECKING:
    from apps.compares.schema.compare_settings import (
        CompareSettingsHighlightThreshold,
        CompareSettingsWeights,
        UpdateCompareSettingsRequest,
    )


def map_compare_weights(weights: CompareSettingsWeights) -> CompareWeightsFields:
    return CompareWeightsFields(
        number_of_users=weights.number_of_users,
        average_content_length=weights.average_content_length,
        **map_metrics(weights),
    )


def _map_highlight_thresholds(
    thresholds: CompareSettingsHighlightThreshold,
) -> CompareSettingsThresholds:
    return CompareSettingsThresholds(
        compare_with_average=thresholds.compare_with_average,
        compare_with_previous=thresholds.compare_with_previous,
        compare_result_with_results=thresholds.compare_result_with_results,
        compare_result_with_averages=thresholds.compare_result_with_averages,
        compare_result_with_scenario=thresholds.compare_result_with_scenario,
        compare_method_with_scenario=thresholds.compare_method_with_scenario,
        compare_averages_with_scenario=thresholds.compare_averages_with_scenario,
    )


def map_compare_settings_patch(
    request: UpdateCompareSettingsRequest,
) -> CompareSettingsPatch:
    fields: CompareSettingsPatch = {}
    if "weights" in request.model_fields_set:
        fields["weights"] = (
            map_compare_weights(request.weights)
            if request.weights is not None
            else None
        )
    if "highlight_threshold" in request.model_fields_set:
        fields["highlight_threshold"] = (
            _map_highlight_thresholds(request.highlight_threshold)
            if request.highlight_threshold is not None
            else None
        )
    return fields
