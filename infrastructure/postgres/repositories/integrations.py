from collections.abc import Sequence

from sqlalchemy import ColumnElement, insert, select, update

from core.integrations import IntegrationPatch, NewIntegration
from infrastructure.postgres.client import PostgresSession
from infrastructure.postgres.models import IntegrationsModel
from infrastructure.postgres.models.base.status import ModelStatus
from infrastructure.postgres.repositories.base import BasePostgresRepository


class IntegrationsRepository(BasePostgresRepository[IntegrationsModel]):
    model = IntegrationsModel

    async def get_by_id(self, integration_id: int) -> IntegrationsModel:
        statement = select(self.model).where(
            self.model.id == integration_id,
            self.model.status == ModelStatus.ACTIVE,
        )
        return (await self.session.execute(statement)).scalar_one()

    async def filter(self, service_id: int) -> Sequence[IntegrationsModel]:
        statement = (
            select(self.model)
            .where(
                self.model.status == ModelStatus.ACTIVE,
                self.model.service_id == service_id,
            )
            .order_by(self.model.order_index)
        )
        return (await self.session.scalars(statement)).all()

    async def create(self, data: NewIntegration) -> IntegrationsModel:
        statement = insert(self.model).values(**data).returning(self.model)
        return (await self.session.execute(statement)).scalar_one()

    async def update(
        self, integration_id: int, data: IntegrationPatch
    ) -> IntegrationsModel | None:
        statement = (
            update(self.model)
            .where(
                self.model.id == integration_id, self.model.status == ModelStatus.ACTIVE
            )
            .values(**data)
            .returning(self.model)
        )
        return await self.session.scalar(statement)

    async def delete(
        self,
        service_id: int | None = None,
        integration_id: int | None = None,
    ) -> None:
        filters: tuple[ColumnElement[bool], ...] = ()
        if service_id:
            filters += (self.model.service_id == service_id,)

        if integration_id:
            filters += (self.model.id == integration_id,)

        if not filters:
            return

        statement = (
            update(self.model).where(*filters).values(status=ModelStatus.DELETED)
        )
        await self.session.execute(statement)


async def get_integrations_repository(
    session: PostgresSession,
) -> IntegrationsRepository:
    return IntegrationsRepository(session=session)
