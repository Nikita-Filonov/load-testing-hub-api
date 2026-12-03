from datetime import datetime
from typing import TypedDict

from core.metrics import ContentLengthFields, MetricsFields, NumberOfUsersFields


class NewRunResult(MetricsFields, NumberOfUsersFields):
    service_id: int
    scenario_id: int
    started_at: datetime
    finished_at: datetime
    trigger_ci_job_url: str | None
    trigger_ci_pipeline_url: str | None
    trigger_ci_project_version: str | None
    load_tests_ci_job_url: str | None
    load_tests_ci_pipeline_url: str | None


class RunResultPatch(TypedDict, total=False):
    comment: str | None


class NewMethodResult(MetricsFields, ContentLengthFields):
    method: str
    protocol: str
    service_id: int
    scenario_id: int


class MethodResultRow(NewMethodResult):
    load_test_result_id: int


class ExceptionResultFields(TypedDict):
    message: str
    details: str
    number_of_exceptions: int


class ExceptionResultRow(ExceptionResultFields):
    load_test_result_id: int
