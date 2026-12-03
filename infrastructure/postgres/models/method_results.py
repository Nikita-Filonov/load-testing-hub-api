from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from infrastructure.postgres.models.base.content_length import ContentLengthModel
from infrastructure.postgres.models.base.metrics import AverageColumns, MetricsModel
from infrastructure.postgres.models.base.status import StatusModel
from tools.protocols import short_method_name

if TYPE_CHECKING:
    from infrastructure.postgres.models import LoadTestResultsModel, ServicesModel


class MethodResultsModel(MetricsModel, ContentLengthModel, StatusModel):
    __tablename__ = "method_results"

    id: Mapped[int] = mapped_column(
        Integer, nullable=False, primary_key=True, autoincrement=True
    )
    method: Mapped[str] = mapped_column(String(200), nullable=False)
    protocol: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    service_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("services.id", ondelete="CASCADE"), nullable=False
    )
    service: Mapped["ServicesModel"] = relationship("ServicesModel")

    scenario_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("scenarios.id", ondelete="CASCADE"), nullable=False
    )

    load_test_result_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("load_test_results.id", ondelete="CASCADE"), nullable=False
    )
    load_test_result: Mapped["LoadTestResultsModel"] = relationship(
        "LoadTestResultsModel"
    )

    def get_compare_title(self) -> str:
        method_name = short_method_name(method=self.method, protocol=self.protocol)
        return f"{self.load_test_result.get_compare_title()}: {method_name}"

    @classmethod
    def get_average_allowed_columns(cls) -> AverageColumns:
        return (*super().get_average_allowed_columns(), cls.average_content_length)
