from types import SimpleNamespace

import pytest

from infrastructure.postgres.models.compare_settings import (
    get_default_compare_settings_highlight_threshold_dict,
    get_default_compare_settings_weights_dict,
)
from services.comparisons.configuration import CompareSettings
from services.comparisons.runs import RunComparisonService
from services.comparisons.scenarios import ScenarioComparisonService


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


@pytest.fixture
def run_comparison_service(
    load_test_results_repository: SimpleNamespace,
    method_results_repository: SimpleNamespace,
    compare_settings_repository: SimpleNamespace,
) -> RunComparisonService:
    return RunComparisonService(
        load_test_results=load_test_results_repository,
        method_results=method_results_repository,
        compare_settings=compare_settings_repository,
    )


@pytest.fixture
def scenario_comparison_service(
    load_test_results_repository: SimpleNamespace,
    method_results_repository: SimpleNamespace,
    compare_settings_repository: SimpleNamespace,
    scenario_settings_repository: SimpleNamespace,
) -> ScenarioComparisonService:
    return ScenarioComparisonService(
        load_test_results=load_test_results_repository,
        method_results=method_results_repository,
        compare_settings=compare_settings_repository,
        scenario_settings=scenario_settings_repository,
    )
