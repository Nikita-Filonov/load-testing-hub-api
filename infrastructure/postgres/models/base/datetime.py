from datetime import datetime
from typing import TypedDict

from sqlalchemy import Column, DateTime
from sqlalchemy.orm import Mapped

from infrastructure.postgres.base import Base


class DatetimeModelDict(TypedDict):
    datetime: datetime


class DatetimeModel(Base):
    __abstract__ = True

    datetime: Mapped[datetime] = Column(DateTime(timezone=True), nullable=False)
