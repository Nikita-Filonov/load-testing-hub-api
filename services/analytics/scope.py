from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class AnalyticsPeriod:
    service_id: int
    scenario_id: int | None
    start_datetime: datetime
    end_datetime: datetime
