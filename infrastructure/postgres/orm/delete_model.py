from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.postgres.orm.abstract_model import AbstractModel
from infrastructure.postgres.orm.query import build_query
from infrastructure.postgres.orm.types import ColumnExpressionType


class DeleteModel(AbstractModel):
    __abstract__ = True

    @classmethod
    async def delete(
        cls, session: AsyncSession, clause_filter: ColumnExpressionType, **kwargs
    ) -> None:
        query = delete(cls).filter_by(**kwargs)
        query = build_query(query, clause_filter=clause_filter)

        await session.execute(query)
