from pydantic import Field, field_validator

from apps.shared.schema.database import DatabaseSchema
from core.metrics import normalize_metric


class ContentLengthSchema(DatabaseSchema):
    average_content_length: float = Field(alias="averageContentLength")

    @field_validator("average_content_length", mode="before")
    def validate_content_length(cls, value: float | None) -> float:
        return normalize_metric(value)
