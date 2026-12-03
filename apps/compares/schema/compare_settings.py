from typing import Self

from pydantic import BaseModel, Field, model_validator

from apps.compares.mappers.compare_settings import map_compare_weights
from apps.shared.schema.database import DatabaseSchema
from apps.shared.schema.metrics.base import MetricsSchema
from apps.shared.schema.metrics.content_length import ContentLengthSchema
from apps.shared.schema.metrics.number_of_users import NumberOfUsersSchema
from core.comparisons.configuration import normalize_weights


class CompareSettingsWeights(MetricsSchema, ContentLengthSchema, NumberOfUsersSchema):
    @model_validator(mode="after")
    def validate_model(self) -> Self:
        normalize_weights(map_compare_weights(self))
        return self


class CompareSettingsHighlightThreshold(DatabaseSchema):
    compare_with_average: float = Field(alias="compareWithAverage")
    compare_with_previous: float = Field(alias="compareWithPrevious")
    compare_result_with_results: float = Field(alias="compareResultWithResults")
    compare_result_with_averages: float = Field(alias="compareResultWithAverages")
    compare_result_with_scenario: float = Field(alias="compareResultWithScenario")
    compare_method_with_scenario: float = Field(alias="compareMethodWithScenario")
    compare_averages_with_scenario: float = Field(alias="compareAveragesWithScenario")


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


class GetCompareSettingsResponse(BaseModel):
    settings: CompareSettings
