from pydantic import BaseModel, Field

from apps.integrations.constants.integrations.environment import (
    IntegrationEnvironmentType,
)
from apps.shared.schema.database import DatabaseSchema
from apps.shared.schema.query import QuerySchema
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


class UpdateIntegrationRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    system_type: IntegrationSystemType | None = Field(alias="systemType", default=None)
    order_index: int | None = Field(alias="orderIndex", default=None)
    url_template: str | None = Field(alias="urlTemplate", default=None)
    environment_type: IntegrationEnvironmentType | None = Field(
        alias="environmentType", default=None
    )


class GetIntegrationsQuery(QuerySchema):
    service_id: int = Field(alias="serviceId")


class GetIntegrationResponse(BaseModel):
    integration: Integration


class GetIntegrationsResponse(BaseModel):
    integrations: list[Integration]


class GetShortIntegrationsResponse(BaseModel):
    integrations: list[ShortIntegration]
