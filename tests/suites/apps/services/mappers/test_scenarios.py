from apps.services.mappers.scenarios import map_scenario_patch
from apps.services.schema.scenarios import UpdateScenarioRequest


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

    patch = map_scenario_patch(UpdateScenarioRequest.model_validate(payload))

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
