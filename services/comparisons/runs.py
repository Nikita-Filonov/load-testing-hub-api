from collections import defaultdict, deque
from datetime import datetime
from typing import Sequence

from infrastructure.postgres.models import (
    LoadTestResultsModel,
    MethodResultsModel,
)
from infrastructure.postgres.repositories.compare_settings import (
    CompareSettingsRepository,
)
from infrastructure.postgres.repositories.load_test_results import (
    LoadTestResultsRepository,
)
from infrastructure.postgres.repositories.method_results import (
    MethodResultsAverages,
    MethodResultsRepository,
)
from services.comparisons.compare import (
    BuildBaseCompareParams,
    BuildMethodResultCompare,
    LoadTestResultCompare,
    MethodResultCompare,
)
from services.comparisons.configuration import CompareSettings
from services.comparisons.context import CompareSettingsContext
from services.comparisons.outcomes import RunComparisonMetrics, RunComparisonReference
from services.comparisons.summary import get_compare_result_with_results_average_summary


def _compare_method_with_run(
    settings: CompareSettings,
    method_result: MethodResultsModel,
    compare_with_method_result: MethodResultsModel,
) -> MethodResultCompare:
    return MethodResultCompare.build(
        params=BuildMethodResultCompare(
            method=method_result.method,
            protocol=method_result.protocol,
            context=CompareSettingsContext.COMPARE_RESULT_WITH_RESULTS,
            settings=settings,
            actual_instance=method_result,
            expected_instance=compare_with_method_result,
        )
    )


def get_single_compare_result_with_results(
    settings: CompareSettings,
    method_results: Sequence[MethodResultsModel],
    load_test_result: LoadTestResultsModel,
    compare_with_method_results: Sequence[MethodResultsModel],
    compare_with_load_test_result: LoadTestResultsModel,
) -> RunComparisonReference:
    references_by_method: dict[tuple[str, str], deque[MethodResultsModel]] = (
        defaultdict(deque)
    )
    for reference in compare_with_method_results:
        references_by_method[reference.method, reference.protocol].append(reference)

    method_compares = []
    for method_result in method_results:
        references = references_by_method.get(
            (method_result.method, method_result.protocol)
        )
        if references:
            method_compares.append(
                _compare_method_with_run(
                    settings=settings,
                    method_result=method_result,
                    compare_with_method_result=references.popleft(),
                )
            )

    return RunComparisonReference(
        method_result_compares=method_compares,
        load_test_result_compare=LoadTestResultCompare.build(
            params=BuildBaseCompareParams(
                context=CompareSettingsContext.COMPARE_RESULT_WITH_RESULTS,
                settings=settings,
                actual_instance=load_test_result,
                expected_instance=compare_with_load_test_result,
            )
        ),
        compare_with_load_test_result=compare_with_load_test_result,
    )


def _compare_method_with_average(
    settings: CompareSettings,
    method_result: MethodResultsModel,
    method_results_averages: MethodResultsAverages,
) -> MethodResultCompare:
    return MethodResultCompare.build(
        params=BuildMethodResultCompare(
            method=method_result.method,
            context=CompareSettingsContext.COMPARE_RESULT_WITH_AVERAGES,
            settings=settings,
            protocol=method_result.protocol,
            actual_instance=method_result,
            expected_instance=method_results_averages,
        ),
    )


class RunComparisonService:
    def __init__(
        self,
        *,
        load_test_results: LoadTestResultsRepository,
        method_results: MethodResultsRepository,
        compare_settings: CompareSettingsRepository,
    ):
        self._load_test_results = load_test_results
        self._method_results = method_results
        self._compare_settings = compare_settings

    async def with_runs(
        self, load_test_result_id: int, reference_ids: list[int]
    ) -> tuple[RunComparisonMetrics, list[RunComparisonReference]]:
        load_test_result = await self._load_test_results.get_by_id(
            load_test_result_id=load_test_result_id
        )
        references = await self._load_test_results.filter_by_ids(ids=reference_ids)

        method_results = await self._method_results.filter_by_load_test_result_id(
            load_test_result_id=load_test_result_id
        )
        compare_with_method_results = (
            await self._method_results.filter_by_load_test_result_ids_groped(
                load_test_result_ids=reference_ids
            )
        )

        compare_settings = CompareSettings.model_validate(
            await self._compare_settings.get_or_create(
                service_id=load_test_result.service_id
            )
        )

        compares = [
            get_single_compare_result_with_results(
                settings=compare_settings,
                method_results=method_results,
                load_test_result=load_test_result,
                compare_with_method_results=compare_with_method_results.get(
                    compare_with_load_test_result.id, []
                ),
                compare_with_load_test_result=compare_with_load_test_result,
            )
            for compare_with_load_test_result in references
        ]

        return (
            get_compare_result_with_results_average_summary(
                compares=compares,
                settings=compare_settings,
                method_results=method_results,
                load_test_result=load_test_result,
            ),
            compares,
        )

    async def with_averages(
        self,
        load_test_result_id: int,
        scenario_id: int | None,
        start_datetime: datetime,
        end_datetime: datetime,
    ) -> RunComparisonMetrics:
        load_test_result = await self._load_test_results.get_by_id(
            load_test_result_id=load_test_result_id
        )
        load_test_result_averages = await self._load_test_results.get_averages(
            service_id=load_test_result.service_id,
            scenario_id=scenario_id,
            end_datetime=end_datetime,
            start_datetime=start_datetime,
        )

        method_results = await self._method_results.filter_by_load_test_result_id(
            load_test_result_id=load_test_result_id
        )
        method_results_averages = (
            await self._method_results.get_averages_for_method_results(
                results=method_results,
                service_id=load_test_result.service_id,
                scenario_id=scenario_id,
                end_datetime=end_datetime,
                start_datetime=start_datetime,
            )
        )

        compare_settings = CompareSettings.model_validate(
            await self._compare_settings.get_or_create(
                service_id=load_test_result.service_id
            )
        )

        return RunComparisonMetrics(
            method_result_compares=[
                _compare_method_with_average(
                    settings=compare_settings,
                    method_result=method_result,
                    method_results_averages=method_results_averages[method_result],
                )
                for method_result in method_results
            ],
            load_test_result_compare=LoadTestResultCompare.build(
                params=BuildBaseCompareParams(
                    context=CompareSettingsContext.COMPARE_RESULT_WITH_AVERAGES,
                    settings=compare_settings,
                    actual_instance=load_test_result,
                    expected_instance=load_test_result_averages,
                )
            ),
        )
