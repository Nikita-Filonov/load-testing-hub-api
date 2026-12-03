from uuid import uuid4

from pydantic import UUID4, BaseModel, Field, RootModel, field_validator

from apps.shared.schema.database import DatabaseSchema
from core.results.ratios import NewRatioResult, RatioFields


class RatioResult(BaseModel):
    id: UUID4 = Field(default_factory=uuid4)
    name: str
    ratio: float
    tasks: list["RatioResult"]

    @field_validator("name")
    @classmethod
    def normalize_task_name(cls, name: str) -> str:
        if "_" not in name:
            return name

        return "".join(word.capitalize() for word in name.split("_"))

    def to_fields(self, *, include_default_id: bool) -> RatioFields:
        fields = RatioFields(
            name=self.name,
            ratio=self.ratio,
            tasks=[
                task.to_fields(include_default_id=include_default_id)
                for task in self.tasks
            ],
        )
        if include_default_id or "id" in self.model_fields_set:
            fields["id"] = str(self.id)
        return fields


class RatioResultList(RootModel):
    root: list[RatioResult] = []

    def to_fields(self, *, include_default_id: bool = True) -> list[RatioFields]:
        return [
            result.to_fields(include_default_id=include_default_id)
            for result in self.root
        ]


class GetRatioResultResponse(DatabaseSchema):
    ratio_total: RatioResultList = Field(default=RatioResultList(), alias="ratioTotal")
    ratio_per_class: RatioResultList = Field(
        default=RatioResultList(), alias="ratioPerClass"
    )


class CreateRatioResultRequest(GetRatioResultResponse):
    load_test_result_id: int = Field(alias="loadTestResultId")

    def to_fields(self) -> NewRatioResult:
        return NewRatioResult(
            load_test_result_id=self.load_test_result_id,
            ratio_total=self.ratio_total.to_fields(),
            ratio_per_class=self.ratio_per_class.to_fields(),
        )
