from collections.abc import Sequence
from datetime import datetime

from infrastructure.postgres.models import (
    MethodResultsModel,
    ScenarioSettingsModel,
)
from infrastructure.postgres.models.scenario_settings import ScenarioMethodSettingsDict
from infrastructure.postgres.repositories.compare_settings import (
    CompareSettingsRepository,
)
from infrastructure.postgres.repositories.load_test_results import (
    LoadTestResultsRepository,
)
from infrastructure.postgres.repositories.method_results import MethodResultsRepository
from infrastructure.postgres.repositories.scenario_settings import (
    ScenarioSettingsRepository,
)
from services.catalog.settings_schema import (
    ScenarioMethodSettings,
    ScenarioResultSettings,
)
from services.comparisons.compare import (
    BuildBaseCompareParams,
    BuildMethodResultCompare,
    LoadTestResultCompare,
    MethodResultCompare,
)
from services.comparisons.configuration import CompareSettings
from services.comparisons.context import CompareSettingsContext
from services.comparisons.outcomes import RunComparisonScenario
from tools.protocols import ProtocolType


def _method_target(
    settings: Sequence[ScenarioMethodSettingsDict], *, method: str, protocol: str
) -> ScenarioMethodSettings | None:
    for target in settings:
        if (
            target.get("method") == method
            and target.get("protocol", ProtocolType.GRPC) == protocol
        ):
            return ScenarioMethodSettings.model_validate(target)
    return None


def _compare_method_with_scenario(
    method_result: MethodResultsModel,
    compare_settings: CompareSettings,
    scenario_settings: ScenarioSettingsModel,
) -> MethodResultCompare:
    target = _method_target(
        scenario_settings.methods_settings,
        method=method_result.method,
        protocol=method_result.protocol,
    )

    return MethodResultCompare.build(
        params=BuildMethodResultCompare(
            method=method_result.method,
            context=CompareSettingsContext.COMPARE_RESULT_WITH_SCENARIO,
            settings=compare_settings,
            protocol=method_result.protocol,
            actual_instance=method_result,
            expected_instance=target,
        ),
    )


class ScenarioComparisonService:
    def __init__(
        self,
        *,
        load_test_results: LoadTestResultsRepository,
        method_results: MethodResultsRepository,
        compare_settings: CompareSettingsRepository,
        scenario_settings: ScenarioSettingsRepository,
    ):
        self._load_test_results = load_test_results
        self._method_results = method_results
        self._compare_settings = compare_settings
        self._scenario_settings = scenario_settings

    async def run(self, load_test_result_id: int) -> RunComparisonScenario:
        load_test_result = await self._load_test_results.get_by_id(
            load_test_result_id=load_test_result_id
        )
        method_results = await self._method_results.filter_by_load_test_result_id(
            load_test_result_id=load_test_result_id
        )

        compare_settings = CompareSettings.model_validate(
            await self._compare_settings.get_or_create(
                service_id=load_test_result.service_id
            )
        )
        scenario_settings = await self._scenario_settings.get_or_create(
            scenario_id=load_test_result.scenario_id
        )

        return RunComparisonScenario(
            scenario=load_test_result.scenario,
            method_result_compares=[
                _compare_method_with_scenario(
                    method_result=method_result,
                    compare_settings=compare_settings,
                    scenario_settings=scenario_settings,
                )
                for method_result in method_results
            ],
            load_test_result_compare=LoadTestResultCompare.build(
                params=BuildBaseCompareParams(
                    context=CompareSettingsContext.COMPARE_RESULT_WITH_SCENARIO,
                    settings=compare_settings,
                    actual_instance=load_test_result,
                    expected_instance=ScenarioResultSettings.model_validate(
                        scenario_settings.result_settings
                    ),
                )
            ),
        )

    async def averages(
        self,
        service_id: int,
        scenario_id: int,
        start_datetime: datetime,
        end_datetime: datetime,
    ) -> LoadTestResultCompare:
        load_test_result_averages = await self._load_test_results.get_averages(
            service_id=service_id,
            scenario_id=scenario_id,
            end_datetime=end_datetime,
            start_datetime=start_datetime,
        )

        compare_settings = CompareSettings.model_validate(
            await self._compare_settings.get_or_create(service_id=service_id)
        )
        scenario_settings = await self._scenario_settings.get_or_create(
            scenario_id=scenario_id
        )

        return LoadTestResultCompare.build(
            params=BuildBaseCompareParams(
                context=CompareSettingsContext.COMPARE_AVERAGES_WITH_SCENARIO,
                settings=compare_settings,
                actual_instance=load_test_result_averages,
                expected_instance=ScenarioResultSettings.model_validate(
                    scenario_settings.result_settings
                ),
            )
        )

    async def method(
        self,
        method: str,
        protocol: ProtocolType,
        service_id: int,
        scenario_id: int,
        start_datetime: datetime,
        end_datetime: datetime,
    ) -> MethodResultCompare:
        method_result_averages = await self._method_results.get_averages(
            method=method,
            protocol=protocol,
            service_id=service_id,
            scenario_id=scenario_id,
            end_datetime=end_datetime,
            start_datetime=start_datetime,
        )

        compare_settings = CompareSettings.model_validate(
            await self._compare_settings.get_or_create(service_id=service_id)
        )
        scenario_settings = await self._scenario_settings.get_or_create(
            scenario_id=scenario_id
        )
        target = _method_target(
            scenario_settings.methods_settings, method=method, protocol=protocol
        )

        return MethodResultCompare.build(
            params=BuildMethodResultCompare(
                method=method,
                context=CompareSettingsContext.COMPARE_METHOD_WITH_SCENARIO,
                settings=compare_settings,
                protocol=protocol,
                actual_instance=method_result_averages,
                expected_instance=target,
            )
        )
