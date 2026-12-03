from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

import pytest
from httpx2 import AsyncClient, Response
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncConnection

from infrastructure.postgres.models import LoadTestResultsModel, MethodResultsModel
from tests.fixtures.domain import START

INGESTED_AT = START + timedelta(days=7)
HTTP_METHOD = "GET /checkout"
GRPC_METHOD = "checkout.v1.Checkout/Submit"
SERVICE = {
    "name": "Checkout",
    "url": "https://checkout.example.test",
    "cluster": "test-cluster",
    "namespace": "checkout",
}
SCENARIO = {
    "name": "Baseline",
    "file": "locustfile.py",
    "tags": ["LATEST"],
    "version": "1.0",
    "numberOfUsers": 10,
    "runtimeDuration": "1m",
    "ratioTotal": [],
    "ratioPerClass": [],
}


def response_json(response: Response, status: int = 200) -> Any:
    assert response.status_code == status, (
        f"{response.request.method} {response.request.url}: {response.text}"
    )
    return response.json()


def metrics(*, rps: float = 100, response_time: float = 100) -> dict[str, float]:
    return {
        "minResponseTime": response_time / 2,
        "maxResponseTime": response_time * 2,
        "medianResponseTime": response_time,
        "averageResponseTime": response_time,
        "numberOfRequests": rps * 60,
        "numberOfFailures": 6,
        "requestsPerSecond": rps,
        "failuresPerSecond": 0.1,
        **{
            f"responseTimePercentile{p}": response_time
            for p in (50, 60, 70, 80, 90, 95, 99, 100)
        },
    }


async def create_service(client: AsyncClient, **overrides: object) -> dict[str, Any]:
    return response_json(await client.post("services", json={**SERVICE, **overrides}))[
        "details"
    ]


async def create_scenario(
    client: AsyncClient, service_id: int, **overrides: object
) -> dict[str, Any]:
    return response_json(
        await client.post(
            "scenarios", json={**SCENARIO, "serviceId": service_id, **overrides}
        )
    )["details"]


async def create_run(
    client: AsyncClient,
    service_id: int,
    scenario_id: int,
    *,
    started_at: datetime = START,
    version: str = "checkout-v1",
    rps: float = 100,
    response_time: float = 100,
) -> dict[str, Any]:
    payload = {
        **metrics(rps=rps, response_time=response_time),
        "serviceId": service_id,
        "scenarioId": scenario_id,
        "startedAt": started_at.isoformat(),
        "finishedAt": (started_at + timedelta(minutes=1)).isoformat(),
        "triggerCIJobUrl": None,
        "triggerCIPipelineUrl": "https://ci.example.test/pipelines/1",
        "triggerCIProjectVersion": version,
        "loadTestsCIJobUrl": None,
        "loadTestsCIPipelineUrl": None,
        "numberOfUsers": 10,
    }
    return response_json(await client.post("load-test-results", json=payload))[
        "details"
    ]


async def create_methods(
    client: AsyncClient,
    service_id: int,
    scenario_id: int,
    result_id: int,
    *,
    rps: float,
) -> dict[str, int]:
    rows = [
        {
            **metrics(rps=rate, response_time=time),
            "method": method,
            "protocol": protocol,
            "averageContentLength": 128,
            "serviceId": service_id,
            "scenarioId": scenario_id,
        }
        for method, protocol, rate, time in (
            (HTTP_METHOD, "http", rps, 100),
            (GRPC_METHOD, "grpc", rps / 2, 60),
        )
    ]
    payload = {"loadTestResultId": result_id, "results": rows}
    result = response_json(await client.post("method-results", json=payload))
    return {row["method"]: row["id"] for row in result["results"]}


async def write_history(
    client: AsyncClient,
    *,
    result_id: int,
    method_id: int,
    started_at: datetime,
    rps: float,
    length: int = 3,
) -> None:
    points = [
        {
            **metrics(rps=rps + index),
            "datetime": (started_at + timedelta(seconds=index * 15)).isoformat(),
            "numberOfUsers": 5 + index,
            "averageContentLength": 128,
        }
        for index in range(length)
    ]
    # Send out of chronological order so the read contract tests the actual ordering.
    points.reverse()
    assert (
        response_json(
            await client.post(
                "load-test-results-history",
                json={"loadTestResultId": result_id, "results": points},
            )
        )
        is None
    )
    assert (
        response_json(
            await client.post(
                "method-results-history",
                json={"methodResultId": method_id, "results": points},
            )
        )
        is None
    )


@dataclass(frozen=True)
class Workload:
    service_id: int
    scenario_id: int
    previous_id: int
    current_id: int
    previous_method: int
    current_method: int
    current_started_at: datetime

    @property
    def period(self) -> dict[str, str | int]:
        # Trends aggregate by ingestion time, while the result list filters by test time.
        return {
            "serviceId": self.service_id,
            "scenarioId": self.scenario_id,
            "startDatetime": (INGESTED_AT - timedelta(days=1)).isoformat(),
            "endDatetime": (INGESTED_AT + timedelta(days=1)).isoformat(),
        }


@pytest.fixture
async def workload(api_client: AsyncClient, api_database: AsyncConnection) -> Workload:
    service = await create_service(api_client)
    scenario = await create_scenario(client=api_client, service_id=service["id"])
    previous = await create_run(
        client=api_client, service_id=service["id"], scenario_id=scenario["id"], rps=80
    )
    previous_methods = await create_methods(
        client=api_client,
        service_id=service["id"],
        scenario_id=scenario["id"],
        result_id=previous["id"],
        rps=80,
    )
    started_at = START + timedelta(days=1)
    current = await create_run(
        client=api_client,
        service_id=service["id"],
        scenario_id=scenario["id"],
        started_at=started_at,
        version="checkout-v2",
        rps=120,
        response_time=80,
    )
    current_methods = await create_methods(
        client=api_client,
        service_id=service["id"],
        scenario_id=scenario["id"],
        result_id=current["id"],
        rps=120,
    )
    # PostgreSQL's now() is constant within the outer test transaction. Seed
    # distinct ingestion times to represent two runs sent on different days.
    for run, ingested_at in (
        (previous, INGESTED_AT),
        (current, INGESTED_AT + timedelta(hours=1)),
    ):
        await api_database.execute(
            update(LoadTestResultsModel)
            .where(LoadTestResultsModel.id == run["id"])
            .values(created_at=ingested_at)
        )
        await api_database.execute(
            update(MethodResultsModel)
            .where(MethodResultsModel.load_test_result_id == run["id"])
            .values(created_at=ingested_at)
        )

    return Workload(
        service_id=service["id"],
        scenario_id=scenario["id"],
        previous_id=previous["id"],
        current_id=current["id"],
        previous_method=previous_methods[HTTP_METHOD],
        current_method=current_methods[HTTP_METHOD],
        current_started_at=started_at,
    )
