from collections.abc import Sequence

from sqlalchemy import ColumnElement, insert, select, update

from core.catalog.fields import NewScenario, ScenarioPatch
from infrastructure.postgres.client import PostgresSession
from infrastructure.postgres.models import ScenariosModel
from infrastructure.postgres.models.base.status import ModelStatus
from infrastructure.postgres.repositories.base import BasePostgresRepository


class ScenariosRepository(BasePostgresRepository[ScenariosModel]):
    model = ScenariosModel

    async def get_by_id(self, scenario_id: int) -> ScenariosModel | None:
        statement = select(self.model).where(
            self.model.id == scenario_id,
            self.model.status == ModelStatus.ACTIVE,
        )
        return await self.session.scalar(statement)

    async def filter(self, service_id: int | None = None) -> Sequence[ScenariosModel]:
        statement = select(self.model).where(self.model.status == ModelStatus.ACTIVE)
        if service_id:
            statement = statement.where(self.model.service_id == service_id)
        return (await self.session.scalars(statement.order_by(self.model.id))).all()

    async def create(self, data: NewScenario) -> ScenariosModel:
        statement = insert(self.model).values(**data).returning(self.model)
        return (await self.session.execute(statement)).scalar_one()

    async def update(
        self, scenario_id: int, data: ScenarioPatch
    ) -> ScenariosModel | None:
        statement = (
            update(self.model)
            .where(
                self.model.id == scenario_id, self.model.status == ModelStatus.ACTIVE
            )
            .values(**data)
            .returning(self.model)
        )
        return await self.session.scalar(statement)

    async def delete(
        self, service_id: int | None = None, scenario_id: int | None = None
    ) -> None:
        filters: tuple[ColumnElement[bool], ...] = ()
        if service_id:
            filters += (self.model.service_id == service_id,)

        if scenario_id:
            filters += (self.model.id == scenario_id,)

        if not filters:
            return

        statement = (
            update(self.model).where(*filters).values(status=ModelStatus.DELETED)
        )
        await self.session.execute(statement)


async def get_scenarios_repository(session: PostgresSession) -> ScenariosRepository:
    return ScenariosRepository(session=session)
