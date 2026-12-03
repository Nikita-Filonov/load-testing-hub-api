from enum import Enum

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.postgres.base import Base


class ModelStatus(str, Enum):
    ACTIVE = 'ACTIVE'
    DELETED = 'DELETED'


class StatusModel(Base):
    __abstract__ = True

    status: Mapped[str] = mapped_column(String(50), nullable=False, default=ModelStatus.ACTIVE)
