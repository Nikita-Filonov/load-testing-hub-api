from datetime import datetime
from typing import Protocol

from services.analytics.scope import AnalyticsPeriod


class AnalyticsPeriodQuery(Protocol):
    service_id: int
    scenario_id: int | None
    start_datetime: datetime
    end_datetime: datetime


def to_analytics_period(query: AnalyticsPeriodQuery) -> AnalyticsPeriod:
    return AnalyticsPeriod(
        service_id=query.service_id,
        scenario_id=query.scenario_id,
        start_datetime=query.start_datetime,
        end_datetime=query.end_datetime,
    )
