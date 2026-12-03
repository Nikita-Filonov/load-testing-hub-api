from dataclasses import dataclass
from typing import TypedDict

from sqlalchemy import Float
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.postgres.base import Base


class ContentLengthModelDict(TypedDict):
    average_content_length: float


def get_default_content_length_model_dict() -> ContentLengthModelDict:
    return ContentLengthModelDict(average_content_length=0.0)


@dataclass
class ContentLengthModelAverages:
    average_content_length: float | None = 0.0


class ContentLengthModel(Base):
    __abstract__ = True

    average_content_length: Mapped[float] = mapped_column(
        Float,
        name="average_content_length",
        default=0.0,
        nullable=False,
    )
