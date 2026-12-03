from pydantic import BaseModel, Field

from apps.shared.schema.database import DatabaseSchema
from apps.shared.schema.metrics.base import MetricsSchema
from apps.shared.schema.metrics.content_length import ContentLengthSchema
from apps.shared.schema.metrics.number_of_users import NumberOfUsersSchema
from core.protocols import ProtocolType


class ScenarioResultSettings(MetricsSchema, NumberOfUsersSchema):
    pass


class ScenarioMethodSettings(MetricsSchema, ContentLengthSchema):
    method: str
    protocol: ProtocolType = ProtocolType.GRPC


class ScenarioSettings(DatabaseSchema):
    scenario_id: int

    result_settings: ScenarioResultSettings = Field(alias="resultSettings")
    methods_settings: list[ScenarioMethodSettings] = Field(alias="methodsSettings")


class UpdateScenarioSettingsRequest(BaseModel):
    result_settings: ScenarioResultSettings | None = Field(
        alias="resultSettings", default=None
    )
    methods_settings: list[ScenarioMethodSettings] | None = Field(
        alias="methodsSettings", default=None
    )


class GetScenarioSettingsResponse(BaseModel):
    settings: ScenarioSettings
