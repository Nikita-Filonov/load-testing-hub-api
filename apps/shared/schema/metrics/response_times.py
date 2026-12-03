from pydantic import Field, field_validator

from apps.shared.schema.database import DatabaseSchema
from core.metrics import normalize_metric


class ResponseTimesSchema(DatabaseSchema):
    min_response_time: float = Field(alias="minResponseTime")
    max_response_time: float = Field(alias="maxResponseTime")
    median_response_time: float = Field(alias="medianResponseTime")
    average_response_time: float = Field(alias="averageResponseTime")

    @field_validator(
        "max_response_time",
        "min_response_time",
        "median_response_time",
        "average_response_time",
        mode="before",
    )
    def validate_response_times(cls, value: float | None) -> float:
        return normalize_metric(value)
