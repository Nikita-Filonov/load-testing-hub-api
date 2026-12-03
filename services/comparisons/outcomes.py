from dataclasses import dataclass

from infrastructure.postgres.models import LoadTestResultsModel, ScenariosModel
from services.comparisons.compare import LoadTestResultCompare, MethodResultCompare


@dataclass(frozen=True, slots=True)
class RunComparisonMetrics:
    method_result_compares: list[MethodResultCompare]
    load_test_result_compare: LoadTestResultCompare


@dataclass(frozen=True, slots=True)
class RunComparisonReference(RunComparisonMetrics):
    compare_with_load_test_result: LoadTestResultsModel


@dataclass(frozen=True, slots=True, kw_only=True)
class RunComparisonResult:
    summary: RunComparisonMetrics
    comparisons: list[RunComparisonReference]


@dataclass(frozen=True, slots=True)
class RunComparisonScenario(RunComparisonMetrics):
    scenario: ScenariosModel
