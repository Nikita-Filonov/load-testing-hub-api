from collections.abc import Sequence

from sqlalchemy import Select, insert, select, update
from sqlalchemy.orm import undefer

from core.catalog.fields import NewService, ServicePatch
from infrastructure.postgres.client import PostgresSession
from infrastructure.postgres.models import ServicesModel
from infrastructure.postgres.models.base.status import ModelStatus
from infrastructure.postgres.repositories.base import BasePostgresRepository


class ServicesRepository(BasePostgresRepository[ServicesModel]):
    model = ServicesModel

    def _active_services_with_counts(self) -> Select[tuple[ServicesModel]]:
        return (
            select(self.model)
            .options(
                undefer(self.model.number_of_scenarios),
                undefer(self.model.number_of_load_test_results),
            )
            .where(self.model.status == ModelStatus.ACTIVE)
        )

    async def get_by_id(self, service_id: int) -> ServicesModel | None:
        statement = self._active_services_with_counts().where(
            self.model.id == service_id
        )
        return await self.session.scalar(statement)

    async def filter(self) -> Sequence[ServicesModel]:
        statement = self._active_services_with_counts().order_by(self.model.id)
        return (await self.session.scalars(statement)).all()

    async def create(self, data: NewService) -> ServicesModel:
        statement = insert(self.model).values(**data).returning(self.model.id)
        service_id = (await self.session.execute(statement)).scalar_one()
        return (
            await self.session.scalars(
                self._active_services_with_counts().where(self.model.id == service_id)
            )
        ).one()

    async def update(self, service_id: int, data: ServicePatch) -> ServicesModel | None:
        statement = (
            update(self.model)
            .where(self.model.id == service_id, self.model.status == ModelStatus.ACTIVE)
            .values(**data)
        )
        await self.session.execute(statement)
        return await self.get_by_id(service_id=service_id)

    async def delete(self, service_id: int) -> None:
        statement = (
            update(self.model)
            .where(self.model.id == service_id)
            .values(status=ModelStatus.DELETED)
        )
        await self.session.execute(statement)


async def get_services_repository(session: PostgresSession) -> ServicesRepository:
    return ServicesRepository(session=session)
