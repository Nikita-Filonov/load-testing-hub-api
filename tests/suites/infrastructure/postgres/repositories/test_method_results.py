from unittest.mock import AsyncMock, Mock

from sqlalchemy.dialects import postgresql
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.postgres.models.method_results import MethodResultsModel
from infrastructure.postgres.repositories.method_results import MethodResultsRepository
from tests.fixtures.domain import END, START


async def test_batch_averages_use_one_query_and_keep_each_method_protocol_and_period() -> (
    None
):
    session = AsyncMock(spec=AsyncSession)
    repository = MethodResultsRepository(session=session)
    http = MethodResultsModel(method="checkout", protocol="http")
    grpc = MethodResultsModel(method="checkout", protocol="grpc")
    duplicate = MethodResultsModel(method="checkout", protocol="http")
    missing = MethodResultsModel(method="refund", protocol="http")
    empty_metrics = dict.fromkeys(
        column.key for column in MethodResultsModel.get_average_allowed_columns()
    )
    session.execute.return_value = Mock(
        mappings=Mock(
            return_value=[
                {
                    **empty_metrics,
                    "method": "checkout",
                    "protocol": "http",
                    "requests_per_second": 60,
                },
                {
                    **empty_metrics,
                    "method": "checkout",
                    "protocol": "grpc",
                    "requests_per_second": 140,
                },
            ]
        ),
    )

    results = await repository.get_averages_for_method_results(
        results=[http, grpc, duplicate, missing],
        service_id=7,
        scenario_id=12,
        start_datetime=START,
        end_datetime=END,
    )

    session.execute.assert_awaited_once()
    statement = session.execute.await_args.args[0].compile(dialect=postgresql.dialect())
    assert tuple(
        statement.params[key]
        for key in ("service_id_1", "scenario_id_1", "created_at_1", "created_at_2")
    ) == (
        7,
        12,
        START,
        END,
    )
    assert list(results) == [http, grpc, duplicate, missing]
    assert [value.requests_per_second for value in results.values()] == [
        60,
        140,
        60,
        None,
    ]


async def test_batch_averages_skip_database_for_empty_method_list() -> None:
    session = AsyncMock(spec=AsyncSession)
    repository = MethodResultsRepository(session=session)

    assert (
        await repository.get_averages_for_method_results(results=[], service_id=7) == {}
    )
    session.execute.assert_not_awaited()
