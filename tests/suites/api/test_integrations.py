from datetime import timedelta

import pytest
from httpx2 import AsyncClient

from tests.fixtures.public_api import Workload, create_service, response_json

pytestmark = pytest.mark.integration


async def add_integration(
    client: AsyncClient, service_id: int, **overrides: object
) -> dict:
    payload = {
        "serviceId": service_id,
        "name": "Run dashboard",
        "systemType": "GRAFANA",
        "environmentType": "PRODUCTION",
        "orderIndex": 1,
        "urlTemplate": "{base_url}/d/load?from={from_time}&to={to_time}",
        **overrides,
    }
    return response_json(await client.post("integrations", json=payload))["integration"]


async def test_integrations_crud_preserves_scope_order_and_short_representation(
    api_client: AsyncClient, workload: Workload
) -> None:
    earlier = await add_integration(client=api_client, service_id=workload.service_id)
    later = await add_integration(
        client=api_client,
        service_id=workload.service_id,
        name="Second dashboard",
        orderIndex=20,
    )
    other = await create_service(
        client=api_client, name="Unrelated", url="https://other.example.test"
    )
    await add_integration(client=api_client, service_id=other["id"])

    params = {"serviceId": workload.service_id}
    assert response_json(await api_client.get("integrations", params=params)) == {
        "integrations": [earlier, later]
    }
    short = response_json(await api_client.get("integrations/short", params=params))[
        "integrations"
    ]
    assert short == [
        {key: item[key] for key in ("id", "name", "systemType", "environmentType")}
        for item in (earlier, later)
    ]

    path = f"integrations/{later['id']}"
    assert response_json(await api_client.get(path)) == {"integration": later}
    updated = {**later, "orderIndex": 0, "name": "Pinned dashboard"}
    assert response_json(
        await api_client.patch(path, json={"orderIndex": 0, "name": "Pinned dashboard"})
    ) == {"integration": updated}
    assert response_json(await api_client.get("integrations", params=params)) == {
        "integrations": [updated, earlier]
    }
    assert response_json(await api_client.delete(path)) is None
    assert response_json(await api_client.get("integrations", params=params)) == {
        "integrations": [earlier]
    }


@pytest.mark.parametrize("system_type", ["GRAFANA", "KIBANA", "KUBERNETES"])
async def test_build_integration_url_uses_run_times_and_configured_host(
    api_client: AsyncClient, workload: Workload, system_type: str
) -> None:
    start = workload.current_started_at
    end = start + timedelta(minutes=1)
    templates = {
        "GRAFANA": (
            "{base_url}/d/load?from={from_time}&to={to_time}",
            f"https://grafana.example.test/d/load?from={int(start.timestamp()) * 1000}&to={int(end.timestamp()) * 1000}",
        ),
        "KIBANA": (
            "{base_url}/app/load?from={from_time}&to={to_time}",
            f"https://kibana.example.test/app/load?from={start:%Y-%m-%dT%H:%M:%S}.000Z&to={end:%Y-%m-%dT%H:%M:%S}.000Z",
        ),
        "KUBERNETES": (
            "{base_url}/workloads",
            "https://kubernetes.example.test/workloads",
        ),
    }
    template, expected = templates[system_type]
    integration = await add_integration(
        client=api_client,
        service_id=workload.service_id,
        systemType=system_type,
        urlTemplate=template,
    )
    response = await api_client.post(
        "integrations/build-integration-url",
        json={
            "integrationId": integration["id"],
            "systemType": system_type,
            "loadTestResultId": workload.current_id,
        },
    )
    assert response_json(response) == {"integrationUrl": expected}
