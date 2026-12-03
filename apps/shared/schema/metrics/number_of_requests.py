from pydantic import Field, field_validator

from apps.shared.schema.database import DatabaseSchema
from core.metrics import normalize_metric


class NumberOfRequestsSchema(DatabaseSchema):
    number_of_requests: float = Field(alias="numberOfRequests")
    number_of_failures: float = Field(alias="numberOfFailures")

    @field_validator("number_of_requests", "number_of_failures", mode="before")
    def validate_number_of_requests(cls, value: float | None) -> float:
        return normalize_metric(value)
