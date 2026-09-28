from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest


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
        delete=AsyncMock(),
    )


@pytest.fixture
def method_results_repository() -> SimpleNamespace:
    return SimpleNamespace(delete=AsyncMock())
