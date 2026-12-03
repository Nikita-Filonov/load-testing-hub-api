from pydantic import BaseModel, Field

from services.catalog.settings_schema import (
    ScenarioMethodSettings,
    ScenarioResultSettings,
)
from tools.schema.database import DatabaseSchema


class ScenarioSettings(DatabaseSchema):
    scenario_id: int

    result_settings: ScenarioResultSettings = Field(alias="resultSettings")
    methods_settings: list[ScenarioMethodSettings] = Field(alias="methodsSettings")


class UpdateScenarioSettingsRequest(BaseModel):
    result_settings: ScenarioResultSettings | None = Field(alias="resultSettings", default=None)
    methods_settings: list[ScenarioMethodSettings] | None = Field(alias="methodsSettings", default=None)


class GetScenarioSettingsResponse(BaseModel):
    settings: ScenarioSettings
