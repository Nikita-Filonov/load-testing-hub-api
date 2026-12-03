from itertools import groupby
from typing import Sequence

from sqlalchemy import select

from core.results.history import HistorySample
from infrastructure.postgres.client import PostgresSession
from infrastructure.postgres.models import LoadTestResultsHistoryModel
from infrastructure.postgres.repositories.base import BasePostgresRepository


class LoadTestResultsHistoryRepository(
    BasePostgresRepository[LoadTestResultsHistoryModel]
):
    model = LoadTestResultsHistoryModel

    async def create_multiple(
        self, *, load_test_result_id: int, samples: Sequence[HistorySample]
    ) -> None:
        self.session.add_all(
            [
                self.model(load_test_result_id=load_test_result_id, **sample)
                for sample in samples
            ]
        )
        await self.session.flush()

    async def filter_by_load_test_result_id(
        self, load_test_result_id: int
    ) -> Sequence[LoadTestResultsHistoryModel]:
        statement = (
            select(self.model)
            .where(self.model.load_test_result_id == load_test_result_id)
            .order_by(self.model.datetime.asc())
        )
        return (await self.session.scalars(statement)).all()

    async def group_by_run_id(
        self, load_test_result_ids: list[int]
    ) -> dict[int, Sequence[LoadTestResultsHistoryModel]]:
        statement = (
            select(self.model)
            .where(self.model.load_test_result_id.in_(load_test_result_ids))
            .order_by(self.model.load_test_result_id.asc(), self.model.datetime.asc())
        )
        results = (await self.session.scalars(statement)).all()

        return {
            load_test_result_id: list(group)
            for load_test_result_id, group in groupby(
                results, key=lambda r: r.load_test_result_id
            )
        }


async def get_load_test_results_history_repository(
    session: PostgresSession,
) -> LoadTestResultsHistoryRepository:
    return LoadTestResultsHistoryRepository(session=session)
