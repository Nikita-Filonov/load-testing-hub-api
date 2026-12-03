from dataclasses import dataclass
from typing import TypedDict

from sqlalchemy import Integer
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.postgres.base import Base


class NumberOfUsersModelDict(TypedDict):
    number_of_users: int


def get_default_number_of_users_model_dict() -> NumberOfUsersModelDict:
    return NumberOfUsersModelDict(number_of_users=0)


@dataclass
class NumberOfUsersModelAverages:
    number_of_users: float | None = 0.0


class NumberOfUsersModel(Base):
    __abstract__ = True

    number_of_users: Mapped[int] = mapped_column(
        Integer,
        name="number_of_users",
        default=0,
        nullable=False
    )
