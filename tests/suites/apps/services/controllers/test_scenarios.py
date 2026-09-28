from types import SimpleNamespace

from apps.services.controllers.scenarios import create_scenario, delete_scenario
from apps.services.schema.scenarios import CreateScenarioRequest, ScenarioTag


async def test_create_scenario_creates_settings_for_new_scenario(
    scenarios_repository: SimpleNamespace,
    scenario_settings_repository: SimpleNamespace,
) -> None:
    request = CreateScenarioRequest(
        name="Baseline",
        file="baseline.py",
        tags=[ScenarioTag.LATEST],
        version="v1",
        serviceId=7,
        ratioTotal=[],
        ratioPerClass=[],
        numberOfUsers=10,
        runtimeDuration="5m",
    )

    response = await create_scenario(request, scenarios_repository, scenario_settings_repository)

    scenarios_repository.create.assert_awaited_once()
    assert scenarios_repository.create.await_args.args[0]["service_id"] == 7
    scenario_settings_repository.get_or_create.assert_awaited_once_with(12)
    assert response.details.id == 12


async def test_delete_scenario_clears_its_results(
    scenarios_repository: SimpleNamespace,
    method_results_repository: SimpleNamespace,
    load_test_results_repository: SimpleNamespace,
) -> None:
    await delete_scenario(
        12,
        scenarios_repository,
        method_results_repository,
        load_test_results_repository,
    )

    for repository in (
        scenarios_repository,
        method_results_repository,
        load_test_results_repository,
    ):
        repository.delete.assert_awaited_once_with(scenario_id=12)
