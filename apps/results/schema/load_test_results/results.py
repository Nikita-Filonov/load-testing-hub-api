from datetime import datetime

from pydantic import BaseModel, Field, computed_field

from apps.results.schema.summary import LoadTestResultSummaryCompare
from apps.services.schema.scenarios import Scenario
from apps.services.schema.services import ShortService
from apps.shared.schema.database import DatabaseSchema
from apps.shared.schema.metrics.base import MetricsSchema
from apps.shared.schema.metrics.number_of_requests import NumberOfRequestsSchema
from apps.shared.schema.metrics.number_of_users import NumberOfUsersSchema
from apps.shared.schema.metrics.percentiles import PercentilesSchema
from apps.shared.schema.metrics.requests_per_second import RequestsPerSecondSchema
from apps.shared.schema.metrics.response_times import ResponseTimesSchema
from apps.shared.schema.query import QuerySchema
from core.results.fields import NewRunResult, RunResultPatch


class ShortLoadTestResult(DatabaseSchema):
    id: int
    service: ShortService
    scenario: Scenario
    trigger_ci_job_url: str | None = Field(alias="triggerCIJobUrl")
    trigger_ci_pipeline_url: str | None = Field(alias="triggerCIPipelineUrl")
    trigger_ci_project_version: str | None = Field(alias="triggerCIProjectVersion")
    load_tests_ci_job_url: str | None = Field(alias="loadTestsCIJobUrl")
    load_tests_ci_pipeline_url: str | None = Field(alias="loadTestsCIPipelineUrl")


class LoadTestResult(
    ShortLoadTestResult,
    NumberOfUsersSchema,
    NumberOfRequestsSchema,
    RequestsPerSecondSchema,
):
    comment: str | None = Field(default=None, max_length=250)
    started_at: datetime = Field(alias="startedAt")
    finished_at: datetime = Field(alias="finishedAt")

    compare: LoadTestResultSummaryCompare | None = None

    @computed_field(alias="duration")
    def duration(self) -> float:
        return (self.finished_at - self.started_at).total_seconds()


class LoadTestResultDetails(LoadTestResult, PercentilesSchema, ResponseTimesSchema): ...


class GetLoadTestResultsQuery(QuerySchema):
    limit: int = 50
    offset: int = 0
    service_id: int = Field(alias="serviceId")
    started_at: datetime | None = Field(default=None, alias="startedAt")
    finished_at: datetime | None = Field(default=None, alias="finishedAt")
    scenario_id: int | None = Field(alias="scenarioId", default=None)
    trigger_ci_project_version: str | None = Field(
        default=None, alias="triggerCIProjectVersion"
    )


class GetLoadTestResultsResponse(BaseModel):
    items: list[LoadTestResult]
    total: int
    limit: int = 10
    offset: int = 0


class GetLoadTestResultDetailsQuery(QuerySchema):
    scenario_id: int | None = Field(alias="scenarioId", default=None)


class GetLoadTestResultDetailsResponse(BaseModel):
    details: LoadTestResultDetails


class CreateLoadTestResultRequest(MetricsSchema, NumberOfUsersSchema):
    service_id: int = Field(alias="serviceId")
    started_at: datetime = Field(alias="startedAt")
    finished_at: datetime = Field(alias="finishedAt")
    scenario_id: int = Field(alias="scenarioId")
    trigger_ci_job_url: str | None = Field(alias="triggerCIJobUrl")
    trigger_ci_pipeline_url: str | None = Field(alias="triggerCIPipelineUrl")
    trigger_ci_project_version: str | None = Field(alias="triggerCIProjectVersion")
    load_tests_ci_job_url: str | None = Field(alias="loadTestsCIJobUrl")
    load_tests_ci_pipeline_url: str | None = Field(alias="loadTestsCIPipelineUrl")

    def to_fields(self) -> NewRunResult:
        return NewRunResult(
            service_id=self.service_id,
            scenario_id=self.scenario_id,
            started_at=self.started_at,
            finished_at=self.finished_at,
            trigger_ci_job_url=self.trigger_ci_job_url,
            trigger_ci_pipeline_url=self.trigger_ci_pipeline_url,
            trigger_ci_project_version=self.trigger_ci_project_version,
            load_tests_ci_job_url=self.load_tests_ci_job_url,
            load_tests_ci_pipeline_url=self.load_tests_ci_pipeline_url,
            number_of_users=self.number_of_users,
            **self.to_metrics(),
        )


class UpdateLoadTestResultQuery(GetLoadTestResultDetailsQuery): ...


class UpdateLoadTestResultRequest(BaseModel):
    comment: str | None = Field(default=None, max_length=250)

    def to_fields(self) -> RunResultPatch:
        if "comment" in self.model_fields_set:
            return RunResultPatch(comment=self.comment)
        return RunResultPatch()
