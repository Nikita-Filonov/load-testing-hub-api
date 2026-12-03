from datetime import datetime

from sqlalchemy import DateTime
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.postgres.base import Base


class DatetimeModel(Base):
    __abstract__ = True

    datetime: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
