from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.postgres.models.base.status import StatusModel


class IntegrationsModel(StatusModel):
    __tablename__ = "integrations"

    id: Mapped[int] = mapped_column(
        Integer, nullable=False, primary_key=True, autoincrement=True
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    system_type: Mapped[str] = mapped_column(String(30), nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)
    url_template: Mapped[str] = mapped_column(Text, nullable=False)
    environment_type: Mapped[str] = mapped_column(String(30), nullable=False)

    service_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("services.id", ondelete="CASCADE"),
        nullable=False,
    )

    def get_ready_url(
            self,
            base_url: str,
            to_time: str | None = None,
            from_time: str | None = None
    ) -> str:
        return self.url_template.format(base_url=base_url, to_time=to_time, from_time=from_time)
