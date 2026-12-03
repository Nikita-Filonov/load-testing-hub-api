from unittest.mock import AsyncMock

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from services.postgres.models.method_results import MethodResultsModel
from services.postgres.repositories.method_results import (
    MethodResultsAverages,
    MethodResultsRepository,
)
from tests.fixtures.domain import END, START


@pytest.mark.xfail(
    strict=True,
    raises=AssertionError,
    reason="Batch method averages currently omit the protocol filter when comparing runs with historical averages",
)
async def test_batch_averages_keep_each_method_protocol_and_the_selected_period(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    repository = MethodResultsRepository(session=AsyncMock(spec=AsyncSession))
    http = MethodResultsModel(method="checkout", protocol="http")
    grpc = MethodResultsModel(method="checkout", protocol="grpc")
    rates = {"http": 60, "grpc": 140}

    async def averages(
        *, protocol: str | None = None, **filters: object
    ) -> MethodResultsAverages:
        assert filters == {
            "method": "checkout",
            "service_id": 7,
            "scenario_id": 12,
            "start_datetime": START,
            "end_datetime": END,
        }
        return MethodResultsAverages(requests_per_second=rates.get(protocol or "", 100))

    monkeypatch.setattr(repository, "get_averages", averages)
    result = await repository.get_averages_for_method_results(
        [http, grpc],
        service_id=7,
        scenario_id=12,
        start_datetime=START,
        end_datetime=END,
    )

    assert {
        row.protocol: value.requests_per_second for row, value in result.items()
    } == rates
