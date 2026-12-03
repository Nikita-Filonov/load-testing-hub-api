from dataclasses import dataclass
from typing import TypedDict

from sqlalchemy import Float
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.postgres.base import Base


class RequestsPerSecondModelDict(TypedDict):
    requests_per_second: float
    failures_per_second: float


def get_default_requests_per_second_model_dict() -> RequestsPerSecondModelDict:
    return RequestsPerSecondModelDict(
        requests_per_second=0.0,
        failures_per_second=0.0
    )


@dataclass
class RequestsPerSecondModelAverages:
    requests_per_second: float | None = 0.0
    failures_per_second: float | None = 0.0


class RequestsPerSecondModel(Base):
    __abstract__ = True

    requests_per_second: Mapped[float] = mapped_column(
        Float,
        name="requests_per_second",
        default=0.0,
        nullable=False
    )
    failures_per_second: Mapped[float] = mapped_column(
        Float,
        name="failures_per_second",
        default=0.0,
        nullable=False,
    )
