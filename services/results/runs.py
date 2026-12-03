from dataclasses import asdict, dataclass
from datetime import datetime

from infrastructure.postgres.models import LoadTestResultsModel
from infrastructure.postgres.repositories.compare_settings import (
    CompareSettingsRepository,
)
from infrastructure.postgres.repositories.load_test_results import (
    LoadTestResultsRepository,
)
from infrastructure.postgres.repositories.method_results import MethodResultsRepository
from services.comparisons.configuration import CompareSettings
from services.results.summaries import get_load_test_result_summary_compare
from services.results.summary_schema import LoadTestResultSummaryCompare
from tools.pagination import Page


@dataclass(frozen=True)
class RunResultsFilter:
    limit: int
    offset: int
    service_id: int
    started_at: datetime | None
    finished_at: datetime | None
    scenario_id: int | None
    trigger_ci_project_version: str | None


@dataclass(frozen=True)
class RunWithComparison:
    result: LoadTestResultsModel
    compare: LoadTestResultSummaryCompare


class RunResultsService:
    def __init__(
        self,
        *,
        results: LoadTestResultsRepository,
        method_results: MethodResultsRepository,
        compare_settings: CompareSettingsRepository,
    ):
        self._results = results
        self._method_results = method_results
        self._compare_settings = compare_settings

    async def list(self, filters: RunResultsFilter) -> Page[RunWithComparison]:
        page = await self._results.filter_with_pagination(**asdict(filters))
        settings = CompareSettings.model_validate(
            await self._compare_settings.get_or_create(service_id=filters.service_id)
        )
        averages = await self._results.get_averages(
            service_id=filters.service_id, scenario_id=filters.scenario_id
        )
        results = page.items
        visible_results = results[:-1] if len(results) == filters.limit + 1 else results

        items = [
            RunWithComparison(
                result=result,
                compare=get_load_test_result_summary_compare(
                    result=result,
                    previous_result=results[index + 1]
                    if index + 1 < len(results)
                    else None,
                    compare_settings=settings,
                    load_test_result_averages=averages,
                ),
            )
            for index, result in enumerate(visible_results)
        ]
        return Page(items=items, total=page.total)

    async def get(self, result_id: int, scenario_id: int | None) -> RunWithComparison:
        result = await self._results.get_by_id(load_test_result_id=result_id)
        previous = await self._results.get_previous(
            service_id=result.service_id,
            scenario_id=scenario_id,
            load_test_result_id=result_id,
        )
        settings = CompareSettings.model_validate(
            await self._compare_settings.get_or_create(service_id=result.service_id)
        )
        averages = await self._results.get_averages(
            service_id=result.service_id, scenario_id=scenario_id
        )
        compare = get_load_test_result_summary_compare(
            result=result,
            previous_result=previous,
            compare_settings=settings,
            load_test_result_averages=averages,
        )
        return RunWithComparison(result=result, compare=compare)

    async def create(self, fields: dict) -> RunWithComparison:
        result = await self._results.create(data=fields)
        return await self.get(result_id=result.id, scenario_id=result.scenario_id)

    async def update(
        self, result_id: int, scenario_id: int | None, fields: dict
    ) -> RunWithComparison:
        await self._results.update(load_test_result_id=result_id, data=fields)
        return await self.get(result_id=result_id, scenario_id=scenario_id)

    async def delete(self, result_id: int) -> None:
        await self._method_results.delete(load_test_result_id=result_id)
        await self._results.delete(load_test_result_id=result_id)
