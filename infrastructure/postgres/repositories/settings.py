from sqlalchemy.dialects.postgresql import insert

from infrastructure.postgres.repositories.base import BasePostgresRepository, ModelT


class SettingsRepository(BasePostgresRepository[ModelT]):
    async def get_or_create_by_primary_key(self, **identity: int) -> ModelT:
        existing = await self.session.get(self.model, identity)
        if existing is not None:
            return existing

        statement = (
            insert(self.model)
            .values(**identity)
            .on_conflict_do_nothing(index_elements=list(identity))
            .returning(self.model)
        )
        created = await self.session.scalar(statement)
        if created is not None:
            return created

        # A concurrent request may have inserted the row since the first read.
        return await self.session.get_one(self.model, identity)
