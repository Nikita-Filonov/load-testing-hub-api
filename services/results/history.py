from collections.abc import Sequence

from core.results.history import HistorySample
from infrastructure.postgres.models import (
    LoadTestResultsHistoryModel,
    MethodResultsHistoryModel,
)
from infrastructure.postgres.repositories.load_test_results_history import (
    LoadTestResultsHistoryRepository,
)
from infrastructure.postgres.repositories.method_results_history import (
    MethodResultsHistoryRepository,
)


class ResultsHistoryService:
    def __init__(
        self,
        *,
        runs: LoadTestResultsHistoryRepository,
        methods: MethodResultsHistoryRepository,
    ):
        self._runs = runs
        self._methods = methods

    async def list_runs(
        self, load_test_result_id: int
    ) -> Sequence[LoadTestResultsHistoryModel]:
        return await self._runs.filter_by_load_test_result_id(
            load_test_result_id=load_test_result_id
        )

    async def list_methods(
        self, method_result_id: int
    ) -> Sequence[MethodResultsHistoryModel]:
        return await self._methods.filter_by_method_result_id(
            method_result_id=method_result_id
        )

    async def create_runs(
        self, load_test_result_id: int, samples: Sequence[HistorySample]
    ) -> None:
        await self._runs.create_multiple(
            load_test_result_id=load_test_result_id, samples=samples
        )

    async def create_methods(
        self, method_result_id: int, samples: Sequence[HistorySample]
    ) -> None:
        await self._methods.create_multiple(
            method_result_id=method_result_id, samples=samples
        )
