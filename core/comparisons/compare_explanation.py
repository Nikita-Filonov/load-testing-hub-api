from dataclasses import dataclass

from core.metrics import MetricKey


@dataclass(frozen=True, slots=True, kw_only=True)
class CompareExplanation:
    metric: MetricKey
    weight: float
    compare: float


@dataclass(frozen=True, slots=True, kw_only=True)
class CompareExplanationSummary:
    compare: float
    explanations: list[CompareExplanation]
