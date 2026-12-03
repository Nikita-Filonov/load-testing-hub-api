from collections.abc import Sequence
from dataclasses import dataclass

from core.results.fields import NewMethodResult
from infrastructure.postgres.models import MethodResultsModel
from infrastructure.postgres.repositories.compare_settings import (
    CompareSettingsRepository,
)
from infrastructure.postgres.repositories.method_results import MethodResultsRepository
from services.comparisons.settings import load_comparison_settings
from services.results.summaries import get_method_result_summary_compare
from services.results.summary import MethodResultSummaryCompare


@dataclass(frozen=True)
class MethodWithComparison:
    result: MethodResultsModel
    compare: MethodResultSummaryCompare


class MethodResultsService:
    def __init__(
        self,
        *,
        results: MethodResultsRepository,
        compare_settings: CompareSettingsRepository,
    ):
        self._results = results
        self._compare_settings = compare_settings

    async def list_for_run(
        self, load_test_result_id: int
    ) -> Sequence[MethodResultsModel]:
        return await self._results.filter_by_load_test_result_id(
            load_test_result_id=load_test_result_id
        )

    async def create(
        self, load_test_result_id: int, rows: Sequence[NewMethodResult]
    ) -> Sequence[MethodResultsModel]:
        await self._results.create_multiple(
            data=[{**row, "load_test_result_id": load_test_result_id} for row in rows]
        )
        return await self.list_for_run(load_test_result_id=load_test_result_id)

    async def get(
        self, result_id: int, scenario_id: int | None
    ) -> MethodWithComparison:
        result = await self._results.get_by_id(method_result_id=result_id)
        previous = await self._results.get_previous(
            method_result_id=result_id,
            method=result.method,
            protocol=result.protocol,
            service_id=result.service_id,
            scenario_id=scenario_id,
        )
        settings = await load_comparison_settings(
            self._compare_settings, service_id=result.service_id
        )
        averages = await self._results.get_averages(
            method=result.method,
            protocol=result.protocol,
            service_id=result.service_id,
            scenario_id=scenario_id,
        )
        compare = get_method_result_summary_compare(
            result=result,
            previous_result=previous,
            compare_settings=settings,
            method_result_averages=averages,
        )
        return MethodWithComparison(result=result, compare=compare)
