from collections.abc import Callable
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from apps.results.constants.method_results.protocol import ProtocolType
from apps.services.schema.scenarios import ScenarioTag
from apps.compares.schema.compare_settings import CompareSettings


START = datetime(2026, 9, 27, 10, tzinfo=timezone.utc)
END = datetime(2026, 9, 27, 11, tzinfo=timezone.utc)


class Record:
    def __init__(self, **values: object) -> None:
        self.__dict__.update(values)

    def to_dict(self) -> dict[str, object]:
        return self.__dict__.copy()

    def get_compare_title(self) -> str:
        return getattr(self, "compare_title", f"#{self.id}")


def metric_values(**overrides: object) -> dict[str, object]:
    values: dict[str, object] = {
        "number_of_users": 10,
        "min_response_time": 50,
        "max_response_time": 150,
        "median_response_time": 100,
        "average_response_time": 100,
        "number_of_requests": 1000,
        "number_of_failures": 10,
        "requests_per_second": 100,
        "failures_per_second": 1,
        "average_content_length": 512,
    }
    values.update({f"response_time_percentile_{percentile}": 100 for percentile in (50, 60, 70, 80, 90, 95, 99, 100)})
    values.update(overrides)
    return values


@pytest.fixture
def record_factory() -> Callable[..., Record]:
    return lambda **overrides: Record(**metric_values(**overrides))


@pytest.fixture
def load_result_record(record_factory: Callable[..., Record]) -> Record:
    return record_factory(
        id=11,
        service_id=7,
        scenario_id=12,
        service=Record(id=7, url="https://service.example.com", name="Example service"),
        scenario=Record(id=12, name="Baseline", tags=[ScenarioTag.LATEST], version="v1"),
        created_at=START,
        started_at=START,
        finished_at=END,
        comment=None,
        trigger_ci_job_url=None,
        trigger_ci_pipeline_url=None,
        trigger_ci_project_version="v1",
        load_tests_ci_job_url=None,
        load_tests_ci_pipeline_url=None,
    )


@pytest.fixture
def method_result_record(record_factory: Callable[..., Record]) -> Record:
    return record_factory(
        id=21,
        method="GET /api/tests",
        protocol=ProtocolType.HTTP,
        service_id=7,
        scenario_id=12,
        load_test_result_id=11,
        created_at=START,
    )


@pytest.fixture
def compare_settings_repository(comparison_settings: CompareSettings) -> SimpleNamespace:
    return SimpleNamespace(
        get_or_create=AsyncMock(return_value=comparison_settings),
        update=AsyncMock(return_value=comparison_settings),
    )
