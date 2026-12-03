from collections.abc import Iterable
from dataclasses import dataclass
from enum import Enum


class ComparePercentDirection(str, Enum):
    HIGHER_IS_BETTER = "HIGHER_IS_BETTER"
    LOWER_IS_BETTER = "LOWER_IS_BETTER"

    def get_percent(self, percent: float) -> float:
        match self:
            case self.LOWER_IS_BETTER:
                return -percent
            case self.HIGHER_IS_BETTER:
                return percent


@dataclass(frozen=True, slots=True, kw_only=True)
class ComparePercentWithWeight:
    weight: float
    percent: float

    def get_percent_with_weight(self) -> float:
        return self.weight * self.percent


def get_compare_percent(
    actual: float, expected: float, direction: ComparePercentDirection
) -> float:
    if actual == 0.0 or expected == 0.0:
        return 0.0

    result = ((actual - expected) / expected) * 100

    return round(direction.get_percent(percent=result), 2)


def get_compare_percent_with_weight(
    compares: Iterable[ComparePercentWithWeight],
) -> float:
    return round(sum(compare.get_percent_with_weight() for compare in compares), 2)
