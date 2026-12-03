from dataclasses import dataclass

from sqlalchemy import Float
from sqlalchemy.orm import Mapped, mapped_column

from core.metrics import ContentLengthFields
from infrastructure.postgres.base import Base


def get_default_content_length_model_dict() -> ContentLengthFields:
    return ContentLengthFields(average_content_length=0.0)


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
