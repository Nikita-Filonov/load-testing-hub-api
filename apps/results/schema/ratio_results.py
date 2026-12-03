from uuid import uuid4

from pydantic import UUID4, BaseModel, Field, RootModel, field_validator

from apps.shared.schema.database import DatabaseSchema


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


class RatioResultList(RootModel):
    root: list[RatioResult] = []


class GetRatioResultResponse(DatabaseSchema):
    ratio_total: RatioResultList = Field(default=RatioResultList(), alias="ratioTotal")
    ratio_per_class: RatioResultList = Field(
        default=RatioResultList(), alias="ratioPerClass"
    )


class CreateRatioResultRequest(GetRatioResultResponse):
    load_test_result_id: int = Field(alias="loadTestResultId")
