from infrastructure.postgres.client import PostgresSession
from infrastructure.postgres.models import RatioResultsModel
from infrastructure.postgres.orm.repository import BasePostgresRepository


class RatioResultsRepository(BasePostgresRepository[RatioResultsModel]):
    model = RatioResultsModel

    async def get_by_load_test_result_id(
            self,
            load_test_result_id: int
    ) -> RatioResultsModel | None:
        return await self.model.get(
            self.session, clause_filter=(self.model.load_test_result_id == load_test_result_id,)
        )

    async def create(self, data: dict) -> RatioResultsModel:
        return await self.model.create(self.session, **data)


async def get_ratio_results_repository(
        session: PostgresSession
) -> RatioResultsRepository:
    return RatioResultsRepository(session=session)
