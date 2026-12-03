from collections.abc import Sequence
from typing import TypedDict

from sqlalchemy import select

from infrastructure.postgres.client import PostgresSession
from infrastructure.postgres.models import ExceptionResultsModel
from infrastructure.postgres.repositories.base import BasePostgresRepository


class ExceptionResultFields(TypedDict):
    message: str
    details: str
    number_of_exceptions: int


class CreateExceptionResultsModelDict(ExceptionResultFields):
    load_test_result_id: int


class ExceptionResultsRepository(BasePostgresRepository[ExceptionResultsModel]):
    model = ExceptionResultsModel

    async def get_by_id(self, exception_result_id: int) -> ExceptionResultsModel | None:
        return await self.session.get(self.model, exception_result_id)

    async def filter_by_load_test_result_id(
        self, load_test_result_id: int
    ) -> Sequence[ExceptionResultsModel]:
        statement = select(self.model).where(
            self.model.load_test_result_id == load_test_result_id
        )
        return (await self.session.scalars(statement)).all()

    async def create_multiple(
        self, data: list[CreateExceptionResultsModelDict]
    ) -> None:
        self.session.add_all([self.model(**row) for row in data])
        await self.session.flush()


async def get_exception_results_repository(
    session: PostgresSession,
) -> ExceptionResultsRepository:
    return ExceptionResultsRepository(session=session)
