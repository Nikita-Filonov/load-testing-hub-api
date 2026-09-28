import pytest

from apps.compares.schema.compare_settings import CompareSettings
from services.postgres.models.compare_settings import (
    get_default_compare_settings_highlight_threshold_dict,
    get_default_compare_settings_weights_dict,
)


@pytest.fixture
def comparison_settings() -> CompareSettings:
    thresholds = get_default_compare_settings_highlight_threshold_dict()
    thresholds["compare_with_average"] = 20
    return CompareSettings.model_validate(
        {
            "service_id": 7,
            "weights": get_default_compare_settings_weights_dict(),
            "highlight_threshold": thresholds,
        }
    )
