from pydantic import BaseModel, Field

from apps.shared.schema.database import DatabaseSchema
from apps.shared.schema.metrics.base import MetricsSchema
from apps.shared.schema.metrics.content_length import ContentLengthSchema
from apps.shared.schema.metrics.number_of_users import NumberOfUsersSchema
from core.catalog.scenario_settings import (
    ScenarioMethodTargets,
    ScenarioResultTargets,
    ScenarioSettingsPatch,
)
from core.protocols import ProtocolType


class ScenarioResultSettings(MetricsSchema, NumberOfUsersSchema):
    def to_fields(self) -> ScenarioResultTargets:
        return ScenarioResultTargets(
            number_of_users=self.number_of_users, **self.to_metrics()
        )


class ScenarioMethodSettings(MetricsSchema, ContentLengthSchema):
    method: str
    protocol: ProtocolType = ProtocolType.GRPC

    def to_fields(self) -> ScenarioMethodTargets:
        fields = ScenarioMethodTargets(
            method=self.method,
            average_content_length=self.average_content_length,
            **self.to_metrics(),
        )
        if "protocol" in self.model_fields_set:
            fields["protocol"] = self.protocol.value
        return fields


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

    def to_fields(self) -> ScenarioSettingsPatch:
        fields: ScenarioSettingsPatch = {}
        if "result_settings" in self.model_fields_set:
            fields["result_settings"] = (
                self.result_settings.to_fields()
                if self.result_settings is not None
                else None
            )
        if "methods_settings" in self.model_fields_set:
            fields["methods_settings"] = (
                [setting.to_fields() for setting in self.methods_settings]
                if self.methods_settings is not None
                else None
            )
        return fields


class GetScenarioSettingsResponse(BaseModel):
    settings: ScenarioSettings
