from collections.abc import Sequence
from dataclasses import asdict

from infrastructure.postgres.models import LoadTestResultsModel
from infrastructure.postgres.repositories.load_test_results import (
    LoadTestResultsAverages,
    LoadTestResultsRepository,
)
from services.analytics.scope import AnalyticsPeriod


class RunAnalyticsService:
    def __init__(self, results: LoadTestResultsRepository):
        self._results = results

    async def list(self, period: AnalyticsPeriod) -> Sequence[LoadTestResultsModel]:
        return await self._results.filter(**asdict(period))

    async def get_average(self, period: AnalyticsPeriod) -> LoadTestResultsAverages:
        return await self._results.get_averages(**asdict(period))
