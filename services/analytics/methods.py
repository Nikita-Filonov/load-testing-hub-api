from collections.abc import Sequence
from dataclasses import asdict

from infrastructure.postgres.models import MethodResultsModel
from infrastructure.postgres.repositories.method_results import (
    MethodResultsAverages,
    MethodResultsRepository,
)
from services.analytics.scope import AnalyticsPeriod


class MethodAnalyticsService:
    def __init__(self, results: MethodResultsRepository):
        self._results = results

    async def list_short(
        self, service_id: int, scenario_id: int | None
    ) -> Sequence[MethodResultsModel]:
        # The short selector uses method names as option keys.
        return await self._results.filter_with_distinct_by_method(
            service_id=service_id,
            scenario_id=scenario_id,
            include_protocol_variants=False,
        )

    async def list_averages(
        self,
        period: AnalyticsPeriod,
        method: str | None = None,
        protocol: str | None = None,
    ) -> dict[MethodResultsModel, MethodResultsAverages]:
        results = await self._results.filter_with_distinct_by_method(
            method=method,
            protocol=protocol,
            service_id=period.service_id,
            scenario_id=period.scenario_id,
        )
        return await self._results.get_averages_for_method_results(
            results=results, **asdict(period)
        )

    async def get_average(
        self,
        period: AnalyticsPeriod,
        method: str,
        protocol: str,
    ) -> MethodResultsAverages:
        return await self._results.get_averages(
            method=method, protocol=protocol, **asdict(period)
        )

    async def list_series(
        self, period: AnalyticsPeriod, method: str, protocol: str | None = None
    ) -> Sequence[MethodResultsModel]:
        return await self._results.filter(
            method=method, protocol=protocol, **asdict(period)
        )
