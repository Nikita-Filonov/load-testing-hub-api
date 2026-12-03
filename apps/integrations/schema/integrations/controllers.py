from pydantic import BaseModel, Field

from apps.integrations.constants.integrations.environment import (
    IntegrationEnvironmentType,
)
from apps.shared.schema.database import DatabaseSchema
from apps.shared.schema.query import QuerySchema
from core.integrations import IntegrationPatch, NewIntegration
from services.integrations.system import IntegrationSystemType


class ShortIntegration(DatabaseSchema):
    id: int
    name: str
    system_type: IntegrationSystemType = Field(alias="systemType")
    environment_type: IntegrationEnvironmentType = Field(alias="environmentType")


class Integration(ShortIntegration):
    order_index: int = Field(alias="orderIndex")
    url_template: str = Field(alias="urlTemplate")


class CreateIntegrationRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    service_id: int = Field(alias="serviceId")
    system_type: IntegrationSystemType = Field(alias="systemType")
    order_index: int = Field(alias="orderIndex")
    url_template: str = Field(alias="urlTemplate")
    environment_type: IntegrationEnvironmentType = Field(alias="environmentType")

    def to_fields(self) -> NewIntegration:
        return NewIntegration(
            name=self.name,
            service_id=self.service_id,
            system_type=self.system_type.value,
            order_index=self.order_index,
            url_template=self.url_template,
            environment_type=self.environment_type.value,
        )


class UpdateIntegrationRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    system_type: IntegrationSystemType | None = Field(alias="systemType", default=None)
    order_index: int | None = Field(alias="orderIndex", default=None)
    url_template: str | None = Field(alias="urlTemplate", default=None)
    environment_type: IntegrationEnvironmentType | None = Field(
        alias="environmentType", default=None
    )

    def to_fields(self) -> IntegrationPatch:
        fields: IntegrationPatch = {}
        if "name" in self.model_fields_set:
            fields["name"] = self.name
        if "system_type" in self.model_fields_set:
            fields["system_type"] = (
                self.system_type.value if self.system_type is not None else None
            )
        if "order_index" in self.model_fields_set:
            fields["order_index"] = self.order_index
        if "url_template" in self.model_fields_set:
            fields["url_template"] = self.url_template
        if "environment_type" in self.model_fields_set:
            fields["environment_type"] = (
                self.environment_type.value
                if self.environment_type is not None
                else None
            )
        return fields


class GetIntegrationsQuery(QuerySchema):
    service_id: int = Field(alias="serviceId")


class GetIntegrationResponse(BaseModel):
    integration: Integration


class GetIntegrationsResponse(BaseModel):
    integrations: list[Integration]


class GetShortIntegrationsResponse(BaseModel):
    integrations: list[ShortIntegration]
