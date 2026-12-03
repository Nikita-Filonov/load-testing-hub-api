from collections.abc import Sequence
from dataclasses import dataclass, replace

from infrastructure.postgres.models import (
    LoadTestResultsHistoryModel,
    MethodResultsHistoryModel,
)
from infrastructure.postgres.repositories.load_test_results import (
    LoadTestResultsRepository,
)
from infrastructure.postgres.repositories.load_test_results_history import (
    LoadTestResultsHistoryRepository,
)
from infrastructure.postgres.repositories.method_results import MethodResultsRepository
from infrastructure.postgres.repositories.method_results_history import (
    MethodResultsHistoryRepository,
)
from tools.base.strings import get_short_method


@dataclass(frozen=True)
class HistorySeries:
    title: str
    results: Sequence[LoadTestResultsHistoryModel | MethodResultsHistoryModel]


def align_history(series: Sequence[HistorySeries]) -> list[HistorySeries]:
    shortest = min((len(item.results) for item in series), default=0)
    return [replace(item, results=item.results[:shortest]) for item in series]


class ComparisonHistoryService:
    def __init__(
        self,
        *,
        runs: LoadTestResultsRepository,
        run_history: LoadTestResultsHistoryRepository,
        methods: MethodResultsRepository,
        method_history: MethodResultsHistoryRepository,
    ):
        self._runs = runs
        self._run_history = run_history
        self._methods = methods
        self._method_history = method_history

    async def runs(
        self, load_test_result_id: int, reference_ids: list[int]
    ) -> list[HistorySeries]:
        references = await self._runs.filter_by_ids_groped(ids=reference_ids)
        current = await self._run_history.filter_by_load_test_result_id(
            load_test_result_id=load_test_result_id
        )
        reference_history = (
            await self._run_history.filter_by_load_test_result_ids_groped(
                load_test_result_ids=reference_ids
            )
        )
        return align_history(
            series=[
                HistorySeries(title="Current", results=current),
                *[
                    HistorySeries(
                        title=references[result_id].get_compare_title(), results=results
                    )
                    for result_id, results in reference_history.items()
                ],
            ]
        )

    async def methods(
        self,
        load_test_result_id: int,
        method: str,
        reference_ids: list[int],
        protocol: str | None = None,
    ) -> list[HistorySeries]:
        result = await self._methods.get_by_method(
            method=method, load_test_result_id=load_test_result_id, protocol=protocol
        )
        if result is None:
            return []
        current = await self._method_history.filter_by_method_result_id(
            method_result_id=result.id
        )
        references = await self._methods.index_for_runs(
            method=method, protocol=result.protocol, load_test_result_ids=reference_ids
        )
        reference_history = (
            await self._method_history.filter_by_method_result_ids_groped(
                method_result_ids=list(references)
            )
        )
        title = f"Current: {get_short_method(method=result.method, protocol=result.protocol)}"
        return align_history(
            series=[
                HistorySeries(title=title, results=current),
                *[
                    HistorySeries(
                        title=references[result_id].get_compare_title(), results=results
                    )
                    for result_id, results in reference_history.items()
                ],
            ]
        )
