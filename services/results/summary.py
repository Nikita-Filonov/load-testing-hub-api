from dataclasses import dataclass

from core.comparisons.compare import LoadTestResultCompare, MethodResultCompare


@dataclass(frozen=True, slots=True, kw_only=True)
class LoadTestResultSummaryCompare:
    previous_id: int | None
    compare_with_average: LoadTestResultCompare
    compare_with_previous: LoadTestResultCompare


@dataclass(frozen=True, slots=True, kw_only=True)
class MethodResultSummaryCompare:
    compare_with_average: MethodResultCompare
    compare_with_previous: MethodResultCompare
