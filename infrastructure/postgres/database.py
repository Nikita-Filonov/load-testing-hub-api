from dataclasses import dataclass

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from config import DatabaseClientConfig


@dataclass(frozen=True, slots=True)
class PostgresDatabase:
    engine: AsyncEngine
    session_factory: async_sessionmaker[AsyncSession]

    async def dispose(self) -> None:
        await self.engine.dispose()


def create_postgres_database(config: DatabaseClientConfig) -> PostgresDatabase:
    engine = create_async_engine(
        config.connection_url,
        pool_size=20,
        max_overflow=30,
        pool_pre_ping=True,
    )
    return PostgresDatabase(
        engine=engine,
        session_factory=async_sessionmaker(
            engine, expire_on_commit=False, autoflush=False
        ),
    )
