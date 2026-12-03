from pydantic import BaseModel, Field

from services.comparisons.configuration import (
    CompareSettings,
    CompareSettingsHighlightThreshold,
    CompareSettingsWeights,
)


class UpdateCompareSettingsRequest(BaseModel):
    weights: CompareSettingsWeights | None = None
    highlight_threshold: CompareSettingsHighlightThreshold | None = Field(
        alias="highlightThreshold", default=None
    )


class GetCompareSettingsResponse(BaseModel):
    settings: CompareSettings
