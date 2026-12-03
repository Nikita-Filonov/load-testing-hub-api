from typing import Sequence

from infrastructure.postgres.client import PostgresSession
from infrastructure.postgres.models import ScenariosModel
from infrastructure.postgres.models.base.status import ModelStatus
from infrastructure.postgres.orm.repository import BasePostgresRepository


class ScenariosRepository(BasePostgresRepository[ScenariosModel]):
    model = ScenariosModel

    async def get_by_id(self, scenario_id: int) -> ScenariosModel | None:
        return await self.model.get(
            self.session,
            clause_filter=(
                self.model.id == scenario_id,
                self.model.status == ModelStatus.ACTIVE
            )
        )

    async def filter(self, service_id: int | None = None) -> Sequence[ScenariosModel]:
        filters = (self.model.status == ModelStatus.ACTIVE,)
        if service_id:
            filters += (self.model.service_id == service_id,)

        return await self.model.filter(
            self.session,
            order_by=(self.model.id,),
            clause_filter=filters
        )

    async def create(self, data: dict) -> ScenariosModel:
        return await self.model.create(self.session, **data)

    async def update(self, scenario_id: int, data: dict):
        return await self.model.update(
            self.session,
            clause_filter=(
                self.model.id == scenario_id,
                self.model.status == ModelStatus.ACTIVE
            ),
            **data
        )

    async def delete(
            self,
            service_id: int | None = None,
            scenario_id: int | None = None
    ):
        filters = ()
        if service_id:
            filters += (self.model.service_id == service_id,)

        if scenario_id:
            filters += (self.model.id == scenario_id,)

        if not filters:
            return

        await self.model.update(
            self.session, clause_filter=filters, status=ModelStatus.DELETED
        )


async def get_scenarios_repository(
        session: PostgresSession
) -> ScenariosRepository:
    return ScenariosRepository(session=session)
