from sqlalchemy import ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.postgres.base import Base


class ExceptionResultsModel(Base):
    __tablename__ = "exception_results"

    id: Mapped[int] = mapped_column(
        Integer, nullable=False, primary_key=True, autoincrement=True
    )
    message: Mapped[str] = mapped_column(Text, nullable=False)
    details: Mapped[str] = mapped_column(Text, nullable=False)
    number_of_exceptions: Mapped[int] = mapped_column(Integer, nullable=False)

    load_test_result_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("load_test_results.id", ondelete="CASCADE"),
        nullable=False
    )
