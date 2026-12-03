from sqlalchemy import JSON, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column

from core.comparisons.fields import CompareSettingsThresholds, CompareSettingsWeights
from infrastructure.postgres.base import Base
from infrastructure.postgres.models.base.content_length import (
    get_default_content_length_model_dict,
)
from infrastructure.postgres.models.base.metrics import (
    get_default_metrics_model_dict,
)
from infrastructure.postgres.models.base.number_of_users import (
    get_default_number_of_users_model_dict,
)


def get_default_compare_settings_weights_dict() -> CompareSettingsWeights:
    defaults = get_default_metrics_model_dict()
    defaults["requests_per_second"] = 0.5
    defaults["average_response_time"] = 0.5

    return CompareSettingsWeights(
        **defaults,
        **get_default_content_length_model_dict(),
        **get_default_number_of_users_model_dict(),
    )


def get_default_compare_settings_highlight_threshold_dict() -> (
    CompareSettingsThresholds
):
    return CompareSettingsThresholds(
        compare_with_average=-50,
        compare_with_previous=-50,
        compare_result_with_results=-50,
        compare_result_with_averages=-50,
        compare_result_with_scenario=-50,
        compare_method_with_scenario=-50,
        compare_averages_with_scenario=-50,
    )


class CompareSettingsModel(Base):
    __tablename__ = "compare_settings"

    weights: Mapped[CompareSettingsWeights] = mapped_column(
        JSON,
        default=get_default_compare_settings_weights_dict,
        nullable=False,
    )
    highlight_threshold: Mapped[CompareSettingsThresholds] = mapped_column(
        JSON,
        default=get_default_compare_settings_highlight_threshold_dict,
        nullable=False,
    )

    service_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("services.id", ondelete="CASCADE"),
        nullable=False,
        primary_key=True,
    )
