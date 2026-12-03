from enum import Enum

from pydantic import Field, computed_field, field_validator

from apps.shared.schema.database import DatabaseSchema
from core.metrics import MetricKey
from core.protocols import ProtocolType


class MetricName(Enum):
    NUMBER_OF_USERS = "Number of users"
    MIN_RESPONSE_TIME = "Min response time (ms)"
    MAX_RESPONSE_TIME = "Max response time (ms)"
    NUMBER_OF_REQUESTS = "Number of requests"
    NUMBER_OF_FAILURES = "Number of failures"
    REQUESTS_PER_SECOND = "Requests per second"
    FAILURES_PER_SECOND = "Failures per second"
    MEDIAN_RESPONSE_TIME = "Median response time (ms)"
    AVERAGE_RESPONSE_TIME = "Average response time (ms)"
    AVERAGE_CONTENT_LENGTH = "Average content length (bytes)"
    RESPONSE_TIME_PERCENTILE_50 = "50%-ile (ms)"
    RESPONSE_TIME_PERCENTILE_60 = "60%-ile (ms)"
    RESPONSE_TIME_PERCENTILE_70 = "70%-ile (ms)"
    RESPONSE_TIME_PERCENTILE_80 = "80%-ile (ms)"
    RESPONSE_TIME_PERCENTILE_90 = "90%-ile (ms)"
    RESPONSE_TIME_PERCENTILE_95 = "95%-ile (ms)"
    RESPONSE_TIME_PERCENTILE_99 = "99%-ile (ms)"
    RESPONSE_TIME_PERCENTILE_100 = "100%-ile (ms)"


class CompareMetric(DatabaseSchema):
    actual: float
    expected: float
    compare: float = Field(json_schema_extra={"readOnly": True})


class CompareExplanation(DatabaseSchema):
    metric: MetricName
    weight: float
    compare: float

    @field_validator("metric", mode="before")
    @classmethod
    def to_metric_name(cls, metric: MetricKey | MetricName | str) -> MetricName | str:
        if isinstance(metric, MetricKey):
            return MetricName[metric.name]
        return metric


class CompareExplanationSummary(DatabaseSchema):
    compare: float = Field(exclude=True)
    explanations: list[CompareExplanation]

    @computed_field(alias="formula")
    def formula(self) -> str:
        explanations = " + ".join(
            [
                f"({explanation.weight} ⋅ {explanation.compare}%)"
                for explanation in self.explanations
            ]
        )
        return (
            f"{explanations} = {self.compare}%" if explanations else f"{self.compare}%"
        )


class ComparisonScore(DatabaseSchema):
    compare: float = Field(json_schema_extra={"readOnly": True})
    explanation: CompareExplanationSummary = Field(json_schema_extra={"readOnly": True})
    highlight: bool = Field(json_schema_extra={"readOnly": True})


class BaseCompare(DatabaseSchema):
    min_response_time: CompareMetric = Field(alias="minResponseTime")
    max_response_time: CompareMetric = Field(alias="maxResponseTime")
    number_of_requests: CompareMetric = Field(alias="numberOfRequests")
    number_of_failures: CompareMetric = Field(alias="numberOfFailures")
    requests_per_second: CompareMetric = Field(alias="requestsPerSecond")
    failures_per_second: CompareMetric = Field(alias="failuresPerSecond")
    median_response_time: CompareMetric = Field(alias="medianResponseTime")
    average_response_time: CompareMetric = Field(alias="averageResponseTime")
    response_time_percentile_50: CompareMetric = Field(alias="responseTimePercentile50")
    response_time_percentile_60: CompareMetric = Field(alias="responseTimePercentile60")
    response_time_percentile_70: CompareMetric = Field(alias="responseTimePercentile70")
    response_time_percentile_80: CompareMetric = Field(alias="responseTimePercentile80")
    response_time_percentile_90: CompareMetric = Field(alias="responseTimePercentile90")
    response_time_percentile_95: CompareMetric = Field(alias="responseTimePercentile95")
    response_time_percentile_99: CompareMetric = Field(alias="responseTimePercentile99")
    response_time_percentile_100: CompareMetric = Field(
        alias="responseTimePercentile100"
    )


class MethodResultCompare(ComparisonScore, BaseCompare):
    method: str
    protocol: ProtocolType
    average_content_length: CompareMetric = Field(alias="averageContentLength")


class LoadTestResultCompare(ComparisonScore, BaseCompare):
    number_of_users: CompareMetric = Field(alias="numberOfUsers")
