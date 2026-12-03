from sqlalchemy import JSON, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from core.catalog.scenario_settings import ScenarioMethodTargets, ScenarioResultTargets
from infrastructure.postgres.base import Base
from infrastructure.postgres.models.base.metrics import get_default_metrics_model_dict
from infrastructure.postgres.models.base.number_of_users import (
    get_default_number_of_users_model_dict,
)


def get_default_scenario_result_settings_dict() -> ScenarioResultTargets:
    return ScenarioResultTargets(
        **get_default_metrics_model_dict(), **get_default_number_of_users_model_dict()
    )


class ScenarioSettingsModel(Base):
    __tablename__ = "scenario_settings"

    result_settings: Mapped[ScenarioResultTargets] = mapped_column(
        JSON,
        default=get_default_scenario_result_settings_dict,
        nullable=False,
    )
    methods_settings: Mapped[list[ScenarioMethodTargets]] = mapped_column(
        JSON, nullable=False, default=list
    )

    scenario_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("scenarios.id", ondelete="CASCADE"),
        nullable=False,
        primary_key=True,
    )
