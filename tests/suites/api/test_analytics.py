from datetime import datetime, timedelta

import pytest
from httpx2 import AsyncClient

from tests.fixtures.public_api import (
    GRPC_METHOD,
    HTTP_METHOD,
    INGESTED_AT,
    Workload,
    response_json,
)

pytestmark = pytest.mark.integration

TIME_SERIES = [
    ("percentiles", "responseTimePercentile95", [100, 80]),
    ("number-of-requests", "numberOfRequests", [4800, 7200]),
    ("requests-per-second", "requestsPerSecond", [80, 120]),
    ("response-times", "averageResponseTime", [100, 80]),
]


async def test_average_analytics_combines_runs_in_selected_scope(
    api_client: AsyncClient, workload: Workload
) -> None:
    metrics = response_json(
        await api_client.get("average-analytics", params=workload.period)
    )["analytics"]
    assert metrics["numberOfUsers"] == 10
    assert metrics["numberOfRequests"] == 6000
    assert metrics["requestsPerSecond"] == 100
    assert metrics["averageResponseTime"] == 90


@pytest.mark.parametrize(("resource", "metric", "expected"), TIME_SERIES)
async def test_result_analytics_uses_ingestion_times(
    api_client: AsyncClient,
    workload: Workload,
    resource: str,
    metric: str,
    expected: list[int],
) -> None:
    path = f"results-analytics/{resource}"
    rows = response_json(await api_client.get(path, params=workload.period))[
        "analytics"
    ]
    assert [row[metric] for row in rows] == expected
    assert [datetime.fromisoformat(row["datetime"]) for row in rows] == [
        INGESTED_AT,
        INGESTED_AT + timedelta(hours=1),
    ]

    outside = {
        **workload.period,
        "startDatetime": "2020-01-01",
        "endDatetime": "2020-01-02",
    }
    assert response_json(await api_client.get(path, params=outside)) == {
        "analytics": []
    }


@pytest.mark.parametrize(
    ("resource", "metric", "expected"),
    [
        ("number-of-requests", "numberOfRequests", [3000, 6000]),
        ("requests-per-second", "requestsPerSecond", [50, 100]),
        ("response-times", "averageResponseTime", [60, 100]),
    ],
)
async def test_method_analytics_keeps_protocols_and_aggregates_by_method(
    api_client: AsyncClient,
    workload: Workload,
    resource: str,
    metric: str,
    expected: list[int],
) -> None:
    data = response_json(
        await api_client.get(f"methods-analytics/{resource}", params=workload.period)
    )
    rows = {row["method"]: row for row in data["analytics"]}
    assert set(rows) == {GRPC_METHOD, HTTP_METHOD}
    assert [
        (rows[name]["protocol"], rows[name][metric])
        for name in (GRPC_METHOD, HTTP_METHOD)
    ] == [("grpc", expected[0]), ("http", expected[1])]


async def test_methods_list_short_and_details_have_consistent_filters(
    api_client: AsyncClient, workload: Workload
) -> None:
    methods = response_json(
        await api_client.get(
            "methods/short",
            params={
                "serviceId": workload.service_id,
                "scenarioId": workload.scenario_id,
            },
        )
    )["methods"]
    assert {(row["method"], row["protocol"]) for row in methods} == {
        (HTTP_METHOD, "http"),
        (GRPC_METHOD, "grpc"),
    }
    assert all(set(row) == {"method", "protocol"} for row in methods)

    params = {**workload.period, "method": HTTP_METHOD, "protocol": "http"}
    rows = response_json(await api_client.get("methods", params=params))["methods"]
    (row,) = rows
    assert row["method"] == HTTP_METHOD
    assert row["protocol"] == "http"
    assert row["requestsPerSecond"] == 100
    assert response_json(
        await api_client.get("methods", params={**params, "protocol": "grpc"})
    ) == {"methods": []}

    details = response_json(await api_client.get("methods/details", params=params))[
        "details"
    ]
    assert details == {
        **row,
        "averageContentLength": 128,
        **{
            f"responseTimePercentile{p}": 100 for p in (50, 60, 70, 80, 90, 95, 99, 100)
        },
    }


@pytest.mark.parametrize(
    ("resource", "metric", "expected"),
    [
        ("percentiles", "responseTimePercentile95", [100, 100]),
        ("number-of-requests", "numberOfRequests", [4800, 7200]),
        ("requests-per-second", "requestsPerSecond", [80, 120]),
        ("response-times", "averageResponseTime", [100, 100]),
    ],
)
async def test_method_details_analytics_returns_only_the_requested_method(
    api_client: AsyncClient,
    workload: Workload,
    resource: str,
    metric: str,
    expected: list[int],
) -> None:
    data = response_json(
        await api_client.get(
            f"methods/details-{resource}-analytics",
            params={**workload.period, "method": HTTP_METHOD},
        )
    )
    assert [row[metric] for row in data["analytics"]] == expected
    assert [datetime.fromisoformat(row["datetime"]) for row in data["analytics"]] == [
        INGESTED_AT,
        INGESTED_AT + timedelta(hours=1),
    ]
