from types import SimpleNamespace

from apps.services.controllers.scenarios import create_scenario, delete_scenario
from apps.services.schema.scenarios import (
    CreateScenarioRequest,
    ScenarioTag,
    UpdateScenarioRequest,
)
from services.catalog.scenarios import ScenarioService


async def test_create_scenario_creates_settings_for_new_scenario(
    scenario_service: ScenarioService,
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

    response = await create_scenario(request=request, service=scenario_service)

    scenarios_repository.create.assert_awaited_once()
    assert scenarios_repository.create.await_args.kwargs["data"]["service_id"] == 7
    scenario_settings_repository.get_or_create.assert_awaited_once_with(scenario_id=12)
    assert response.details.id == 12


async def test_delete_scenario_clears_its_results(
    scenario_service: ScenarioService,
    scenarios_repository: SimpleNamespace,
    method_results_repository: SimpleNamespace,
    load_test_results_repository: SimpleNamespace,
) -> None:
    await delete_scenario(scenario_id=12, service=scenario_service)

    for repository in (
        scenarios_repository,
        method_results_repository,
        load_test_results_repository,
    ):
        repository.delete.assert_awaited_once_with(scenario_id=12)


def test_scenario_patch_preserves_nested_ratio_field_presence() -> None:
    payload = {
        "ratioTotal": [
            {
                "name": "checkout_user",
                "ratio": 1,
                "tasks": [
                    {
                        "id": "5aa592a1-b448-427a-a8de-11dc163787ff",
                        "name": "get_checkout",
                        "ratio": 1,
                        "tasks": [],
                    }
                ],
            }
        ],
        "ratioPerClass": None,
    }

    patch = UpdateScenarioRequest.model_validate(payload).to_fields()

    assert patch == {
        "ratio_total": [
            {
                "name": "CheckoutUser",
                "ratio": 1,
                "tasks": [
                    {
                        "id": "5aa592a1-b448-427a-a8de-11dc163787ff",
                        "name": "GetCheckout",
                        "ratio": 1,
                        "tasks": [],
                    }
                ],
            }
        ],
        "ratio_per_class": None,
    }
