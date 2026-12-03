from sqlalchemy import JSON, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.postgres.models.base.status import StatusModel
from infrastructure.postgres.models.ratio_results import RatioResultDict


class ScenariosModel(StatusModel):
    __tablename__ = "scenarios"

    id: Mapped[int] = mapped_column(
        Integer, nullable=False, primary_key=True, autoincrement=True
    )
    tags: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=[])
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    file: Mapped[str] = mapped_column(String(250), nullable=False)
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    ratio_total: Mapped[list[RatioResultDict]] = mapped_column(
        JSON, nullable=False, default=[]
    )
    ratio_per_class: Mapped[list[RatioResultDict]] = mapped_column(
        JSON, nullable=False, default=[]
    )
    number_of_users: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    runtime_duration: Mapped[str] = mapped_column(String(50), nullable=False, default='0s')

    service_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("services.id", ondelete="CASCADE"),
        nullable=False
    )
