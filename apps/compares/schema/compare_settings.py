from typing import Self

from pydantic import BaseModel, Field, model_validator

from apps.shared.schema.database import DatabaseSchema
from apps.shared.schema.metrics.base import MetricsSchema
from apps.shared.schema.metrics.content_length import ContentLengthSchema
from apps.shared.schema.metrics.number_of_users import NumberOfUsersSchema
from core.comparisons.configuration import normalize_weights
from core.comparisons.fields import CompareSettingsPatch, CompareSettingsThresholds
from core.comparisons.fields import CompareSettingsWeights as CompareWeightsFields


class CompareSettingsWeights(MetricsSchema, ContentLengthSchema, NumberOfUsersSchema):
    @model_validator(mode="after")
    def validate_model(self) -> Self:
        normalize_weights(self.to_fields())
        return self

    def to_fields(self) -> CompareWeightsFields:
        return CompareWeightsFields(
            number_of_users=self.number_of_users,
            average_content_length=self.average_content_length,
            **self.to_metrics(),
        )


class CompareSettingsHighlightThreshold(DatabaseSchema):
    compare_with_average: float = Field(alias="compareWithAverage")
    compare_with_previous: float = Field(alias="compareWithPrevious")
    compare_result_with_results: float = Field(alias="compareResultWithResults")
    compare_result_with_averages: float = Field(alias="compareResultWithAverages")
    compare_result_with_scenario: float = Field(alias="compareResultWithScenario")
    compare_method_with_scenario: float = Field(alias="compareMethodWithScenario")
    compare_averages_with_scenario: float = Field(alias="compareAveragesWithScenario")

    def to_fields(self) -> CompareSettingsThresholds:
        return CompareSettingsThresholds(
            compare_with_average=self.compare_with_average,
            compare_with_previous=self.compare_with_previous,
            compare_result_with_results=self.compare_result_with_results,
            compare_result_with_averages=self.compare_result_with_averages,
            compare_result_with_scenario=self.compare_result_with_scenario,
            compare_method_with_scenario=self.compare_method_with_scenario,
            compare_averages_with_scenario=self.compare_averages_with_scenario,
        )


class CompareSettings(DatabaseSchema):
    service_id: int = Field(alias="serviceId")
    weights: CompareSettingsWeights
    highlight_threshold: CompareSettingsHighlightThreshold = Field(
        alias="highlightThreshold"
    )


class UpdateCompareSettingsRequest(BaseModel):
    weights: CompareSettingsWeights | None = None
    highlight_threshold: CompareSettingsHighlightThreshold | None = Field(
        alias="highlightThreshold", default=None
    )

    def to_fields(self) -> CompareSettingsPatch:
        fields: CompareSettingsPatch = {}
        if "weights" in self.model_fields_set:
            fields["weights"] = (
                self.weights.to_fields() if self.weights is not None else None
            )
        if "highlight_threshold" in self.model_fields_set:
            fields["highlight_threshold"] = (
                self.highlight_threshold.to_fields()
                if self.highlight_threshold is not None
                else None
            )
        return fields


class GetCompareSettingsResponse(BaseModel):
    settings: CompareSettings
