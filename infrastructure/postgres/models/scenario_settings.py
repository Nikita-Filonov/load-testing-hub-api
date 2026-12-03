from typing import NotRequired

from sqlalchemy import JSON, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.postgres.models.base.content_length import ContentLengthModelDict
from infrastructure.postgres.models.base.metrics import (
    MetricsModelDict,
    get_default_metrics_model_dict,
)
from infrastructure.postgres.models.base.number_of_users import (
    NumberOfUsersModelDict,
    get_default_number_of_users_model_dict,
)
from infrastructure.postgres.base import Base


class ScenarioResultSettingsDict(MetricsModelDict, NumberOfUsersModelDict):
    pass


def get_default_scenario_result_settings_dict() -> ScenarioResultSettingsDict:
    return ScenarioResultSettingsDict(
        **get_default_metrics_model_dict(), **get_default_number_of_users_model_dict()
    )


class ScenarioMethodSettingsDict(MetricsModelDict, ContentLengthModelDict):
    method: str
    protocol: NotRequired[str]


class ScenarioSettingsModel(Base):
    __tablename__ = "scenario_settings"

    result_settings: Mapped[ScenarioResultSettingsDict] = mapped_column(
        JSON,
        default=get_default_scenario_result_settings_dict,
        nullable=False,
    )
    methods_settings: Mapped[list[ScenarioMethodSettingsDict]] = mapped_column(
        JSON, nullable=False, default=list
    )

    scenario_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("scenarios.id", ondelete="CASCADE"),
        nullable=False,
        primary_key=True,
    )
