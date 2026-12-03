from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from services.results.methods import MethodResultsService
from services.results.runs import RunResultsService


@pytest.fixture
def load_test_result() -> SimpleNamespace:
    return SimpleNamespace(
        started_at=datetime(2026, 9, 27, 10, 0, tzinfo=timezone.utc),
        finished_at=datetime(2026, 9, 27, 10, 5, tzinfo=timezone.utc),
    )


@pytest.fixture
def load_test_results_repository(load_test_result: SimpleNamespace) -> SimpleNamespace:
    return SimpleNamespace(
        get_by_id=AsyncMock(return_value=load_test_result),
        get_previous=AsyncMock(),
        get_averages=AsyncMock(),
        filter=AsyncMock(),
        filter_with_pagination=AsyncMock(),
        filter_by_ids=AsyncMock(),
        filter_by_ids_groped=AsyncMock(),
        create=AsyncMock(),
        update=AsyncMock(),
        delete=AsyncMock(),
    )


@pytest.fixture
def method_results_repository() -> SimpleNamespace:
    return SimpleNamespace(
        get_by_id=AsyncMock(),
        get_by_method=AsyncMock(),
        get_previous=AsyncMock(),
        get_averages=AsyncMock(),
        get_averages_for_method_results=AsyncMock(),
        filter=AsyncMock(),
        filter_with_distinct_by_method=AsyncMock(),
        filter_by_load_test_result_id=AsyncMock(),
        filter_by_load_test_result_ids_groped=AsyncMock(),
        index_for_runs=AsyncMock(),
        create_multiple=AsyncMock(),
        delete=AsyncMock(),
    )


@pytest.fixture
def run_results_service(
    load_test_results_repository: SimpleNamespace,
    method_results_repository: SimpleNamespace,
    compare_settings_repository: SimpleNamespace,
) -> RunResultsService:
    return RunResultsService(
        results=load_test_results_repository,
        method_results=method_results_repository,
        compare_settings=compare_settings_repository,
    )


@pytest.fixture
def method_results_service(
    method_results_repository: SimpleNamespace,
    compare_settings_repository: SimpleNamespace,
) -> MethodResultsService:
    return MethodResultsService(
        results=method_results_repository, compare_settings=compare_settings_repository
    )
