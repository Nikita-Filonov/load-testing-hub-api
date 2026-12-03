from itertools import groupby
from typing import Sequence

from sqlalchemy import select

from infrastructure.postgres.client import PostgresSession
from infrastructure.postgres.models import MethodResultsHistoryModel
from infrastructure.postgres.models.base.content_length import ContentLengthModelDict
from infrastructure.postgres.models.base.datetime import DatetimeModelDict
from infrastructure.postgres.models.base.metrics import MetricsModelDict
from infrastructure.postgres.models.base.number_of_users import NumberOfUsersModelDict
from infrastructure.postgres.repositories.base import BasePostgresRepository


class CreateMethodResultsHistoryModelDict(
    MetricsModelDict, DatetimeModelDict, NumberOfUsersModelDict, ContentLengthModelDict
):
    method_result_id: int


class MethodResultsHistoryRepository(BasePostgresRepository[MethodResultsHistoryModel]):
    model = MethodResultsHistoryModel

    async def create_multiple(
        self, data: list[CreateMethodResultsHistoryModelDict]
    ) -> None:
        self.session.add_all([self.model(**row) for row in data])
        await self.session.flush()

    async def filter_by_method_result_id(
        self, method_result_id: int
    ) -> Sequence[MethodResultsHistoryModel]:
        statement = (
            select(self.model)
            .where(self.model.method_result_id == method_result_id)
            .order_by(self.model.datetime.asc())
        )
        return (await self.session.scalars(statement)).all()

    async def filter_by_method_result_ids_groped(
        self, method_result_ids: list[int]
    ) -> dict[int, Sequence[MethodResultsHistoryModel]]:
        statement = (
            select(self.model)
            .where(self.model.method_result_id.in_(method_result_ids))
            .order_by(self.model.method_result_id.asc(), self.model.datetime.asc())
        )
        results = (await self.session.scalars(statement)).all()

        return {
            method_result_id: list(results)
            for method_result_id, results in groupby(
                results, key=lambda r: r.method_result_id
            )
        }


async def get_method_results_history_repository(
    session: PostgresSession,
) -> MethodResultsHistoryRepository:
    return MethodResultsHistoryRepository(session=session)
