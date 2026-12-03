from pydantic import Field, field_validator

from apps.shared.schema.database import DatabaseSchema
from core.metrics import normalize_metric


class NumberOfUsersSchema(DatabaseSchema):
    number_of_users: float = Field(alias="numberOfUsers")

    @field_validator("number_of_users", mode="before")
    def validate_number_of_users(cls, value: float | None) -> float:
        return normalize_metric(value)
