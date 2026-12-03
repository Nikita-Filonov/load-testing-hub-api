from httpx2 import AsyncClient
import pytest

from tests.fixtures.public_api import (
    HTTP_METHOD,
    SERVICE,
    Workload,
    create_scenario,
    create_service,
    metrics,
    response_json,
)

pytestmark = pytest.mark.integration


async def test_service_crud_preserves_details_and_counters(
    api_client: AsyncClient, workload: Workload
) -> None:
    service_id = workload.service_id
    summary = {
        "id": service_id,
        "name": SERVICE["name"],
        "url": SERVICE["url"] + "/",
        "numberOfScenarios": 1,
        "numberOfLoadTestResults": 2,
    }
    assert response_json(await api_client.get("services")) == {"services": [summary]}
    assert response_json(await api_client.get(f"services/{service_id}")) == {
        "service": summary
    }

    details = {
        **summary,
        "cluster": SERVICE["cluster"],
        "namespace": SERVICE["namespace"],
    }
    assert response_json(await api_client.get(f"services/details/{service_id}")) == {
        "details": details
    }
    changed = await api_client.patch(
        f"services/{service_id}", json={"name": "Updated checkout"}
    )
    assert response_json(changed) == {
        "details": {**details, "name": "Updated checkout"}
    }

    other = await create_service(
        client=api_client, name="Billing", url="https://billing.example.test"
    )
    assert response_json(await api_client.delete(f"services/{service_id}")) is None

    result = response_json(await api_client.get("services"))
    assert [item["id"] for item in result["services"]] == [other["id"]]
    assert response_json(
        await api_client.get("scenarios", params={"serviceId": service_id})
    ) == {"scenarios": []}
    assert (
        response_json(
            await api_client.get("load-test-results", params={"serviceId": service_id})
        )["total"]
        == 0
    )
    assert response_json(
        await api_client.get(
            "method-results", params={"loadTestResultId": workload.current_id}
        )
    ) == {"results": []}


async def test_scenario_crud_keeps_service_scope_and_removes_its_results(
    api_client: AsyncClient, workload: Workload
) -> None:
    scenario_id = workload.scenario_id
    other_service = await create_service(
        client=api_client, name="Billing", url="https://billing.example.test"
    )
    other = await create_scenario(client=api_client, service_id=other_service["id"])

    summary = {
        "id": scenario_id,
        "name": "Baseline",
        "tags": ["LATEST"],
        "version": "1.0",
    }
    assert response_json(await api_client.get(f"scenarios/{scenario_id}")) == {
        "scenario": summary
    }
    assert response_json(
        await api_client.get("scenarios", params={"serviceId": workload.service_id})
    ) == {"scenarios": [summary]}
    details = {
        **summary,
        "file": "locustfile.py",
        "ratioTotal": [],
        "ratioPerClass": [],
        "numberOfUsers": 10,
        "runtimeDuration": "1m",
    }
    assert response_json(await api_client.get(f"scenarios/details/{scenario_id}")) == {
        "details": details
    }
    changed = await api_client.patch(
        f"scenarios/{scenario_id}", json={"tags": ["EXPERIMENT"], "numberOfUsers": 25}
    )
    assert response_json(changed) == {
        "details": {**details, "tags": ["EXPERIMENT"], "numberOfUsers": 25}
    }

    assert response_json(await api_client.delete(f"scenarios/{scenario_id}")) is None
    assert response_json(
        await api_client.get("scenarios", params={"serviceId": workload.service_id})
    ) == {"scenarios": []}
    assert (
        response_json(
            await api_client.get(
                "load-test-results", params={"serviceId": workload.service_id}
            )
        )["total"]
        == 0
    )
    assert (
        response_json(await api_client.get(f"scenarios/{other['id']}"))["scenario"][
            "id"
        ]
        == other["id"]
    )


async def test_scenario_settings_patch_preserves_other_targets(
    api_client: AsyncClient, workload: Workload
) -> None:
    path = f"scenario-settings/{workload.scenario_id}"
    original = response_json(await api_client.get(path))["settings"]
    assert original["methodsSettings"] == []
    assert original["resultSettings"]["requestsPerSecond"] == 0

    result_targets = {**metrics(rps=90), "numberOfUsers": 25}
    method_targets = [
        {
            **metrics(rps=70),
            "averageContentLength": 128,
            "method": HTTP_METHOD,
            "protocol": "http",
        }
    ]
    response_json(await api_client.patch(path, json={"resultSettings": result_targets}))
    updated = response_json(
        await api_client.patch(path, json={"methodsSettings": method_targets})
    )["settings"]

    assert updated["resultSettings"] == result_targets
    assert updated["methodsSettings"] == method_targets
    assert response_json(await api_client.get(path)) == {"settings": updated}
