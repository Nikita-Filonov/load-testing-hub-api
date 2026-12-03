from sqlalchemy import ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.postgres.models.base.content_length import ContentLengthModel
from infrastructure.postgres.models.base.datetime import DatetimeModel
from infrastructure.postgres.models.base.metrics import MetricsModel
from infrastructure.postgres.models.base.number_of_users import NumberOfUsersModel


class LoadTestResultsHistoryModel(
    MetricsModel,
    DatetimeModel,
    NumberOfUsersModel,
    ContentLengthModel
):
    __tablename__ = "load_test_results_history"

    id: Mapped[int] = mapped_column(Integer, nullable=False, primary_key=True, autoincrement=True)

    load_test_result_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("load_test_results.id", ondelete="CASCADE"),
        nullable=False
    )
