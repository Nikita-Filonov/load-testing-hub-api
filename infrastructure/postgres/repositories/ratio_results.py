from sqlalchemy import insert, select

from core.results.ratios import NewRatioResult
from infrastructure.postgres.client import PostgresSession
from infrastructure.postgres.models import RatioResultsModel
from infrastructure.postgres.repositories.base import BasePostgresRepository


class RatioResultsRepository(BasePostgresRepository[RatioResultsModel]):
    model = RatioResultsModel

    async def get_by_load_test_result_id(
        self, load_test_result_id: int
    ) -> RatioResultsModel | None:
        statement = select(self.model).where(
            self.model.load_test_result_id == load_test_result_id
        )
        return await self.session.scalar(statement)

    async def create(self, data: NewRatioResult) -> RatioResultsModel:
        statement = insert(self.model).values(**data).returning(self.model)
        return (await self.session.execute(statement)).scalar_one()


async def get_ratio_results_repository(
    session: PostgresSession,
) -> RatioResultsRepository:
    return RatioResultsRepository(session=session)
