from enum import Enum

from pydantic import BaseModel, Field

from apps.results.schema.ratio_results import RatioResultList
from apps.shared.schema.database import DatabaseSchema
from apps.shared.schema.query import QuerySchema
from core.catalog.fields import NewScenario, ScenarioPatch


class ScenarioTag(str, Enum):
    LEGACY = "LEGACY"
    LATEST = "LATEST"
    EXPERIMENT = "EXPERIMENT"


class Scenario(DatabaseSchema):
    id: int
    name: str
    tags: list[ScenarioTag]
    version: str


class ScenarioDetails(Scenario):
    file: str
    ratio_total: RatioResultList = Field(alias="ratioTotal")
    ratio_per_class: RatioResultList = Field(alias="ratioPerClass")
    number_of_users: int = Field(alias="numberOfUsers")
    runtime_duration: str = Field(alias="runtimeDuration")


class GetScenariosQuery(QuerySchema):
    service_id: int = Field(alias="serviceId")


class GetScenariosResponse(BaseModel):
    scenarios: list[Scenario]


class GetScenarioResponse(BaseModel):
    scenario: Scenario


class UpdateScenarioRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    file: str | None = Field(default=None, min_length=1, max_length=250)
    tags: list[ScenarioTag] | None = None
    version: str | None = Field(default=None, min_length=1, max_length=50)
    ratio_total: RatioResultList | None = Field(alias="ratioTotal", default=None)
    ratio_per_class: RatioResultList | None = Field(alias="ratioPerClass", default=None)
    number_of_users: int | None = Field(alias="numberOfUsers", default=None)
    runtime_duration: str | None = Field(
        alias="runtimeDuration", default=None, min_length=1, max_length=50
    )

    def to_fields(self) -> ScenarioPatch:
        fields: ScenarioPatch = {}
        if "name" in self.model_fields_set:
            fields["name"] = self.name
        if "file" in self.model_fields_set:
            fields["file"] = self.file
        if "tags" in self.model_fields_set:
            fields["tags"] = (
                [tag.value for tag in self.tags] if self.tags is not None else None
            )
        if "version" in self.model_fields_set:
            fields["version"] = self.version
        if "ratio_total" in self.model_fields_set:
            fields["ratio_total"] = (
                self.ratio_total.to_fields(include_default_id=False)
                if self.ratio_total is not None
                else None
            )
        if "ratio_per_class" in self.model_fields_set:
            fields["ratio_per_class"] = (
                self.ratio_per_class.to_fields(include_default_id=False)
                if self.ratio_per_class is not None
                else None
            )
        if "number_of_users" in self.model_fields_set:
            fields["number_of_users"] = self.number_of_users
        if "runtime_duration" in self.model_fields_set:
            fields["runtime_duration"] = self.runtime_duration
        return fields


class CreateScenarioRequest(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    file: str = Field(min_length=1, max_length=250)
    tags: list[ScenarioTag]
    version: str = Field(min_length=1, max_length=50)
    service_id: int = Field(alias="serviceId")
    ratio_total: RatioResultList = Field(alias="ratioTotal", default=RatioResultList())
    ratio_per_class: RatioResultList = Field(
        alias="ratioPerClass", default=RatioResultList()
    )
    number_of_users: int = Field(alias="numberOfUsers")
    runtime_duration: str = Field(alias="runtimeDuration", min_length=1, max_length=50)

    def to_fields(self) -> NewScenario:
        return NewScenario(
            service_id=self.service_id,
            name=self.name,
            file=self.file,
            tags=[tag.value for tag in self.tags],
            version=self.version,
            ratio_total=self.ratio_total.to_fields(),
            ratio_per_class=self.ratio_per_class.to_fields(),
            number_of_users=self.number_of_users,
            runtime_duration=self.runtime_duration,
        )


class GetScenarioDetailsResponse(BaseModel):
    details: ScenarioDetails
