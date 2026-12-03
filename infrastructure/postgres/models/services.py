from sqlalchemy import Integer, String, func, select
from sqlalchemy.orm import column_property, Mapped, mapped_column

from infrastructure.postgres.models import LoadTestResultsModel, ScenariosModel
from infrastructure.postgres.models.base.status import ModelStatus, StatusModel


class ServicesModel(StatusModel):
    __tablename__ = "services"

    id: Mapped[int] = mapped_column(
        Integer, nullable=False, primary_key=True, autoincrement=True
    )
    url: Mapped[str] = mapped_column(String(250), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    cluster: Mapped[str | None] = mapped_column(String(100), nullable=True)
    namespace: Mapped[str | None] = mapped_column(String(250), nullable=True)

    number_of_scenarios: Mapped[int] = column_property(
        select(func.count(ScenariosModel.id).label('number_of_scenarios'))
        .filter(
            ScenariosModel.status == ModelStatus.ACTIVE,
            ScenariosModel.service_id == id
        )
        .correlate_except(ScenariosModel)
        .scalar_subquery(),
        deferred=True
    )
    number_of_load_test_results: Mapped[int] = column_property(
        select(func.count(LoadTestResultsModel.id).label('number_of_load_test_results'))
        .filter(
            LoadTestResultsModel.status == ModelStatus.ACTIVE,
            LoadTestResultsModel.service_id == id
        )
        .correlate_except(LoadTestResultsModel)
        .scalar_subquery(),
        deferred=True
    )
