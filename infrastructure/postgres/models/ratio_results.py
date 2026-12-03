from sqlalchemy import JSON, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from core.results.ratios import RatioFields
from infrastructure.postgres.base import Base


class RatioResultsModel(Base):
    __tablename__ = "ratio_results"

    ratio_total: Mapped[list[RatioFields]] = mapped_column(JSON, nullable=False)
    ratio_per_class: Mapped[list[RatioFields]] = mapped_column(JSON, nullable=False)

    load_test_result_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("load_test_results.id", ondelete="CASCADE"),
        nullable=False,
        primary_key=True,
    )
