from pydantic import BaseModel, Field, HttpUrl

from apps.shared.schema.database import DatabaseSchema
from core.catalog.fields import NewService, ServicePatch


class ShortService(DatabaseSchema):
    id: int
    url: HttpUrl
    name: str


class Service(ShortService):
    number_of_scenarios: int = Field(alias="numberOfScenarios")
    number_of_load_test_results: int = Field(alias="numberOfLoadTestResults")


class ServiceDetails(Service):
    cluster: str
    namespace: str


class CreateServiceRequest(BaseModel):
    url: HttpUrl = Field(max_length=250)
    name: str = Field(min_length=1, max_length=100)
    cluster: str = Field(min_length=1, max_length=100)
    namespace: str = Field(min_length=1, max_length=250)

    def to_fields(self) -> NewService:
        return NewService(
            url=str(self.url),
            name=self.name,
            cluster=self.cluster,
            namespace=self.namespace,
        )


class UpdateServiceRequest(BaseModel):
    url: HttpUrl | None = Field(default=None, max_length=250)
    name: str | None = Field(default=None, min_length=1, max_length=100)
    cluster: str | None = Field(default=None, min_length=1, max_length=100)
    namespace: str | None = Field(default=None, min_length=1, max_length=250)

    def to_fields(self) -> ServicePatch:
        fields: ServicePatch = {}
        if "url" in self.model_fields_set:
            fields["url"] = str(self.url) if self.url is not None else None
        if "name" in self.model_fields_set:
            fields["name"] = self.name
        if "cluster" in self.model_fields_set:
            fields["cluster"] = self.cluster
        if "namespace" in self.model_fields_set:
            fields["namespace"] = self.namespace
        return fields


class GetServicesResponse(BaseModel):
    services: list[Service]


class GetServiceResponse(BaseModel):
    service: Service


class GetServiceDetailsResponse(BaseModel):
    details: ServiceDetails
