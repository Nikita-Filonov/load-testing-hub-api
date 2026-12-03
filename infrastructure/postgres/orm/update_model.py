from typing import Self

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.postgres.orm.abstract_model import AbstractModel
from infrastructure.postgres.orm.query import build_query
from infrastructure.postgres.orm.types import ColumnExpressionType


class UpdateModel(AbstractModel):
    __abstract__ = True

    @classmethod
    async def update(
        cls, session: AsyncSession, clause_filter: ColumnExpressionType, **kwargs
    ) -> Self | None:
        query = update(cls).values(**kwargs).returning(cls)
        query = build_query(query, clause_filter=clause_filter)

        result = await session.execute(query)
        return result.scalars().first()
