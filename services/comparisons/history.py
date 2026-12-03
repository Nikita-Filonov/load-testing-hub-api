from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace

from infrastructure.postgres.models import (
    LoadTestResultsHistoryModel,
    LoadTestResultsModel,
    MethodResultsHistoryModel,
    MethodResultsModel,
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
from tools.protocols import short_method_name


@dataclass(frozen=True)
class HistorySeries:
    title: str
    results: Sequence[LoadTestResultsHistoryModel | MethodResultsHistoryModel]


def align_history(series: Sequence[HistorySeries]) -> list[HistorySeries]:
    shortest = min((len(item.results) for item in series), default=0)
    return [replace(item, results=item.results[:shortest]) for item in series]


def _build_comparison_series(
    *,
    current: HistorySeries,
    references: Mapping[int, LoadTestResultsModel | MethodResultsModel],
    reference_history: Mapping[
        int, Sequence[LoadTestResultsHistoryModel | MethodResultsHistoryModel]
    ],
) -> list[HistorySeries]:
    series = [current]
    for result_id, samples in reference_history.items():
        title = references[result_id].get_compare_title()
        series.append(HistorySeries(title=title, results=samples))

    return align_history(series=series)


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
        current = await self._run_history.filter_by_load_test_result_id(
            load_test_result_id=load_test_result_id
        )

        references = await self._runs.index_by_ids(ids=reference_ids)
        reference_history = await self._run_history.group_by_run_id(
            load_test_result_ids=reference_ids
        )

        return _build_comparison_series(
            current=HistorySeries(title="Current", results=current),
            references=references,
            reference_history=reference_history,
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

        method_name = short_method_name(method=result.method, protocol=result.protocol)
        current = await self._method_history.filter_by_method_result_id(
            method_result_id=result.id
        )

        references = await self._methods.index_for_runs(
            method=method, protocol=result.protocol, load_test_result_ids=reference_ids
        )
        reference_history = await self._method_history.group_by_method_result_id(
            method_result_ids=list(references)
        )

        return _build_comparison_series(
            current=HistorySeries(title=f"Current: {method_name}", results=current),
            references=references,
            reference_history=reference_history,
        )
