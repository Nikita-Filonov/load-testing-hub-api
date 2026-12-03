from typing import Annotated

from fastapi import Depends

from infrastructure.postgres.dependencies import (
    CompareSettingsRepositoryDependency,
    LoadTestResultsHistoryRepositoryDependency,
    LoadTestResultsRepositoryDependency,
    MethodResultsHistoryRepositoryDependency,
    MethodResultsRepositoryDependency,
    ScenarioSettingsRepositoryDependency,
)
from services.comparisons.history import ComparisonHistoryService
from services.comparisons.runs import RunComparisonService
from services.comparisons.scenarios import ScenarioComparisonService
from services.comparisons.settings import ComparisonSettingsService


def get_run_comparison_service(
    runs: LoadTestResultsRepositoryDependency,
    methods: MethodResultsRepositoryDependency,
    settings: CompareSettingsRepositoryDependency,
) -> RunComparisonService:
    return RunComparisonService(
        load_test_results=runs, method_results=methods, compare_settings=settings
    )


def get_scenario_comparison_service(
    runs: LoadTestResultsRepositoryDependency,
    methods: MethodResultsRepositoryDependency,
    settings: CompareSettingsRepositoryDependency,
    scenarios: ScenarioSettingsRepositoryDependency,
) -> ScenarioComparisonService:
    return ScenarioComparisonService(
        load_test_results=runs,
        method_results=methods,
        compare_settings=settings,
        scenario_settings=scenarios,
    )


def get_comparison_history_service(
    runs: LoadTestResultsRepositoryDependency,
    run_history: LoadTestResultsHistoryRepositoryDependency,
    methods: MethodResultsRepositoryDependency,
    method_history: MethodResultsHistoryRepositoryDependency,
) -> ComparisonHistoryService:
    return ComparisonHistoryService(
        runs=runs,
        run_history=run_history,
        methods=methods,
        method_history=method_history,
    )


def get_comparison_settings_service(
    settings: CompareSettingsRepositoryDependency,
) -> ComparisonSettingsService:
    return ComparisonSettingsService(settings=settings)


RunComparisonServiceDependency = Annotated[
    RunComparisonService, Depends(get_run_comparison_service)
]
ScenarioComparisonServiceDependency = Annotated[
    ScenarioComparisonService, Depends(get_scenario_comparison_service)
]
ComparisonHistoryServiceDependency = Annotated[
    ComparisonHistoryService, Depends(get_comparison_history_service)
]
ComparisonSettingsServiceDependency = Annotated[
    ComparisonSettingsService, Depends(get_comparison_settings_service)
]
