from typing import Generic, TypeVar

from sqlalchemy.ext.asyncio import AsyncSession

from infrastructure.postgres.base import Base

ModelT = TypeVar("ModelT", bound=Base)


class BasePostgresRepository(Generic[ModelT]):
    model: type[ModelT]

    def __init__(self, session: AsyncSession):
        self.session = session
