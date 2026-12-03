import pytest
from pydantic import ValidationError

from infrastructure.postgres.models.compare_settings import (
    get_default_compare_settings_weights_dict,
)
from services.comparisons.configuration import CompareSettingsWeights


def test_compare_settings_reject_weights_above_one() -> None:
    weights = get_default_compare_settings_weights_dict()
    weights["number_of_users"] = 0.1

    with pytest.raises(ValidationError, match="Sum of metrics weight"):
        CompareSettingsWeights.model_validate(weights)
