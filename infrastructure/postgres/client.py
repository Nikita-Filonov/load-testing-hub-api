from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from infrastructure.postgres.database import PostgresDatabase


def get_postgres_session_factory(request: Request) -> async_sessionmaker[AsyncSession]:
    database: PostgresDatabase = request.app.state.postgres
    return database.session_factory


async def get_postgres_session(
    session_factory: Annotated[
        async_sessionmaker[AsyncSession], Depends(get_postgres_session_factory)
    ],
) -> AsyncIterator[AsyncSession]:
    # Repository calls in one request share this transaction, including writes made by GET handlers.
    async with session_factory.begin() as session:
        yield session


PostgresSession = Annotated[
    AsyncSession, Depends(get_postgres_session, scope="function")
]
