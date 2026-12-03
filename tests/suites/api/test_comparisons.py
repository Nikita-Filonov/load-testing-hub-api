from datetime import datetime, timedelta

import pytest
from httpx2 import AsyncClient
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncConnection

from infrastructure.postgres.models import MethodResultsModel
from tests.fixtures.domain import START
from tests.fixtures.public_api import (
    HTTP_METHOD,
    INGESTED_AT,
    Workload,
    create_run,
    metrics,
    response_json,
    write_history,
)

pytestmark = pytest.mark.integration


async def test_compare_settings_patches_one_section_at_a_time(
    api_client: AsyncClient, workload: Workload
) -> None:
    path = f"compare-settings/{workload.service_id}"
    original = response_json(await api_client.get(path))["settings"]
    assert original["serviceId"] == workload.service_id
    weights = dict.fromkeys(original["weights"], 0.0)
    weights["requestsPerSecond"] = 1
    expected = {**original, "weights": weights}
    assert response_json(await api_client.patch(path, json={"weights": weights})) == {
        "settings": expected
    }

    threshold = {**expected["highlightThreshold"], "compareWithAverage": -25}
    expected["highlightThreshold"] = threshold
    assert response_json(
        await api_client.patch(path, json={"highlightThreshold": threshold})
    ) == {"settings": expected}
    assert response_json(await api_client.get(path)) == {"settings": expected}

    invalid = await api_client.patch(
        path, json={"weights": {**weights, "averageResponseTime": 0.5}}
    )
    errors = response_json(response=invalid, status=422)["detail"]
    assert errors[0]["loc"] == ["body", "weights"]
    assert response_json(await api_client.get(path)) == {"settings": expected}


async def test_comparison_with_multiple_runs_accepts_repeated_query_parameters(
    api_client: AsyncClient, workload: Workload
) -> None:
    reference = await create_run(
        client=api_client,
        service_id=workload.service_id,
        scenario_id=workload.scenario_id,
        rps=100,
        version="third",
    )
    path = "compares/compare-result-with-results"
    response = await api_client.get(
        path,
        params=[
            ("loadTestResultId", workload.current_id),
            ("compareWithLoadTestResults", workload.previous_id),
            ("compareWithLoadTestResults", reference["id"]),
        ],
    )
    body = response_json(response)
    compares = {
        row["compareWithLoadTestResult"]["id"]: row["loadTestResultCompare"]
        for row in body["compares"]
    }
    assert set(compares) == {workload.previous_id, reference["id"]}
    assert compares[workload.previous_id]["requestsPerSecond"]["expected"] == 80
    assert compares[reference["id"]]["requestsPerSecond"]["expected"] == 100
    metric = body["summary"]["loadTestResultCompare"]["requestsPerSecond"]
    assert (metric["actual"], metric["expected"]) == (120, 90)

    empty = response_json(
        await api_client.get(path, params={"loadTestResultId": workload.current_id})
    )
    assert empty["compares"] == []


async def test_run_comparison_with_averages_uses_run_and_method_population(
    api_client: AsyncClient, workload: Workload
) -> None:
    params = {**workload.period, "loadTestResultId": workload.current_id}
    compare = response_json(
        await api_client.get("compares/compare-result-with-averages", params=params)
    )["compare"]
    run = compare["loadTestResultCompare"]["averageResponseTime"]
    assert (run["actual"], run["expected"]) == (80, 90)
    methods = {row["method"]: row for row in compare["methodResultCompares"]}
    method = methods[HTTP_METHOD]["requestsPerSecond"]
    assert (method["actual"], method["expected"]) == (120, 100)


async def test_run_comparisons_keep_methods_separate_by_protocol(
    api_client: AsyncClient, api_database: AsyncConnection, workload: Workload
) -> None:
    current_only = "DELETE /current-only"
    for result_id, rows in (
        (workload.previous_id, [(HTTP_METHOD, "grpc", 40)]),
        (workload.current_id, [(current_only, "http", 30), (HTTP_METHOD, "grpc", 180)]),
    ):
        created = response_json(
            await api_client.post(
                "method-results",
                json={
                    "loadTestResultId": result_id,
                    "results": [
                        {
                            **metrics(rps=rate),
                            "method": method,
                            "protocol": protocol,
                            "averageContentLength": 128,
                            "serviceId": workload.service_id,
                            "scenarioId": workload.scenario_id,
                        }
                        for method, protocol, rate in rows
                    ],
                },
            )
        )
        await api_database.execute(
            update(MethodResultsModel)
            .where(MethodResultsModel.id.in_([row["id"] for row in created["results"]]))
            .values(created_at=INGESTED_AT)
        )

    response_json(
        await api_client.patch(
            f"scenario-settings/{workload.scenario_id}",
            json={
                "methodsSettings": [
                    {
                        **metrics(rps=rate),
                        "method": HTTP_METHOD,
                        "protocol": protocol,
                        "averageContentLength": 128,
                    }
                    for protocol, rate in (("http", 70), ("grpc", 140))
                ]
            },
        )
    )

    params = {"loadTestResultId": workload.current_id}
    runs = response_json(
        await api_client.get(
            "compares/compare-result-with-results",
            params={**params, "compareWithLoadTestResults": workload.previous_id},
        )
    )
    averages = response_json(
        await api_client.get(
            "compares/compare-result-with-averages",
            params={**params, **workload.period},
        )
    )
    scenario = response_json(
        await api_client.get("compares/compare-result-with-scenario", params=params)
    )

    for comparison, expected in (
        (runs["compares"][0], {"http": 80, "grpc": 40}),
        (runs["summary"], {"http": 80, "grpc": 40}),
        (averages["compare"], {"http": 100, "grpc": 110}),
        (scenario["compare"], {"http": 70, "grpc": 140}),
    ):
        method_metrics = {
            row["protocol"]: row["requestsPerSecond"]
            for row in comparison["methodResultCompares"]
            if row["method"] == HTTP_METHOD
        }
        assert {
            protocol: metric["expected"] for protocol, metric in method_metrics.items()
        } == expected
        assert {
            protocol: metric["actual"] for protocol, metric in method_metrics.items()
        } == {
            "http": 120,
            "grpc": 180,
        }

    assert all(
        row["method"] != current_only
        for row in runs["compares"][0]["methodResultCompares"]
    )
    unpaired = next(
        row
        for row in runs["summary"]["methodResultCompares"]
        if row["method"] == current_only
    )
    assert unpaired["requestsPerSecond"] == {
        "actual": 30.0,
        "expected": 0.0,
        "compare": 0.0,
    }

    short_methods = response_json(
        await api_client.get(
            "methods/short",
            params={
                "serviceId": workload.service_id,
                "scenarioId": workload.scenario_id,
            },
        )
    )["methods"]
    assert [
        row["protocol"] for row in short_methods if row["method"] == HTTP_METHOD
    ] == ["http"]
    all_methods = response_json(
        await api_client.get("methods", params=workload.period)
    )["methods"]
    assert {row["protocol"] for row in all_methods if row["method"] == HTTP_METHOD} == {
        "http",
        "grpc",
    }

    grpc = response_json(
        await api_client.get(
            "methods/details",
            params={**workload.period, "method": HTTP_METHOD, "protocol": "grpc"},
        )
    )["details"]
    assert (grpc["protocol"], grpc["requestsPerSecond"]) == ("grpc", 110)

    for protocol, rates in (("http", [80, 120]), ("grpc", [40, 180])):
        trend = response_json(
            await api_client.get(
                "methods/details-requests-per-second-analytics",
                params={**workload.period, "method": HTTP_METHOD, "protocol": protocol},
            )
        )["analytics"]
        assert sorted(point["requestsPerSecond"] for point in trend) == rates


async def test_scenario_comparisons_use_the_same_target_settings(
    api_client: AsyncClient, workload: Workload
) -> None:
    response_json(
        await api_client.patch(
            f"scenario-settings/{workload.scenario_id}",
            json={
                "resultSettings": {**metrics(rps=90), "numberOfUsers": 10},
                "methodsSettings": [
                    {
                        **metrics(rps=70),
                        "averageContentLength": 128,
                        "method": HTTP_METHOD,
                        "protocol": "http",
                    }
                ],
            },
        )
    )
    result = response_json(
        await api_client.get(
            "compares/compare-result-with-scenario",
            params={"loadTestResultId": workload.current_id},
        )
    )["compare"]
    assert result["scenario"]["id"] == workload.scenario_id
    assert result["loadTestResultCompare"]["requestsPerSecond"]["expected"] == 90
    methods = {row["method"]: row for row in result["methodResultCompares"]}
    assert methods[HTTP_METHOD]["requestsPerSecond"]["expected"] == 70

    average = response_json(
        await api_client.get(
            "compares/compare-averages-with-scenario", params=workload.period
        )
    )
    metric = average["compare"]["requestsPerSecond"]
    assert (metric["actual"], metric["expected"]) == (100, 90)

    method = response_json(
        await api_client.get(
            "compares/compare-method-with-scenario",
            params={**workload.period, "method": HTTP_METHOD, "protocol": "http"},
        )
    )["compare"]
    assert method["method"] == HTTP_METHOD
    metric = method["requestsPerSecond"]
    assert (metric["actual"], metric["expected"]) == (100, 70)


@pytest.fixture
async def histories(api_client: AsyncClient, workload: Workload) -> Workload:
    await write_history(
        client=api_client,
        result_id=workload.previous_id,
        method_id=workload.previous_method,
        started_at=START,
        rps=80,
        length=2,
    )
    await write_history(
        client=api_client,
        result_id=workload.current_id,
        method_id=workload.current_method,
        started_at=workload.current_started_at,
        rps=120,
    )
    return workload


@pytest.mark.parametrize("kind", ["load-test", "method"])
@pytest.mark.parametrize(
    ("metric_group", "metric", "current_values", "previous_values"),
    [
        ("response-times", "averageResponseTime", [100, 100], [100, 100]),
        ("number-of-users", "numberOfUsers", [5, 6], [5, 6]),
        ("number-of-requests", "numberOfRequests", [7200, 7260], [4800, 4860]),
        ("requests-per-second", "requestsPerSecond", [120, 121], [80, 81]),
    ],
)
async def test_comparison_history_aligns_the_metric_series_to_the_shorter_run(
    api_client: AsyncClient,
    histories: Workload,
    kind: str,
    metric_group: str,
    metric: str,
    current_values: list[int],
    previous_values: list[int],
) -> None:
    params = {
        "loadTestResultId": histories.current_id,
        "compareWithLoadTestResults": histories.previous_id,
    }
    if kind == "method":
        params["method"] = HTTP_METHOD
    data = response_json(
        await api_client.get(
            f"compares/compare-{kind}-results-history-{metric_group}", params=params
        )
    )
    current, previous = data["compares"]

    assert current["title"].startswith("Current")
    assert "checkout-v1" in previous["title"]
    assert [row["metrics"][metric] for row in current["results"]] == current_values
    assert [row["metrics"][metric] for row in previous["results"]] == previous_values
    assert [datetime.fromisoformat(row["datetime"]) for row in current["results"]] == [
        histories.current_started_at,
        histories.current_started_at + timedelta(seconds=15),
    ]


async def test_partial_weights_can_be_saved_and_used_in_comparisons(
    api_client: AsyncClient,
    workload: Workload,
) -> None:
    settings_path = f"compare-settings/{workload.service_id}"
    original = response_json(await api_client.get(settings_path))["settings"]
    weights = dict.fromkeys(original["weights"], 0.0)
    weights["requestsPerSecond"] = 0.5
    response_json(await api_client.patch(settings_path, json={"weights": weights}))

    body = response_json(
        await api_client.get(
            "compares/compare-result-with-results",
            params={
                "loadTestResultId": workload.current_id,
                "compareWithLoadTestResults": workload.previous_id,
            },
        )
    )

    run = body["compares"][0]["loadTestResultCompare"]
    assert run["requestsPerSecond"]["compare"] == 50
    assert run["compare"] == 25
    assert run["explanation"]["formula"] == "(0.5 ⋅ 50.0%) = 25.0%"


async def test_method_history_filters_references_by_protocol(
    api_client: AsyncClient,
    histories: Workload,
) -> None:
    for run_id, rate in ((histories.previous_id, 500), (histories.current_id, 600)):
        response_json(
            await api_client.post(
                "method-results",
                json={
                    "loadTestResultId": run_id,
                    "results": [
                        {
                            **metrics(rps=rate),
                            "method": HTTP_METHOD,
                            "protocol": "grpc",
                            "averageContentLength": 128,
                            "serviceId": histories.service_id,
                            "scenarioId": histories.scenario_id,
                        }
                    ],
                },
            )
        )
        methods = response_json(
            await api_client.get(
                "method-results",
                params={"loadTestResultId": run_id},
            )
        )["results"]
        grpc_id = next(
            row["id"]
            for row in methods
            if row["method"] == HTTP_METHOD and row["protocol"] == "grpc"
        )
        response_json(
            await api_client.post(
                "method-results-history",
                json={
                    "methodResultId": grpc_id,
                    "results": [
                        {
                            **metrics(rps=rate),
                            "datetime": START.isoformat(),
                            "numberOfUsers": 10,
                            "averageContentLength": 128,
                        }
                    ],
                },
            )
        )

    params = {
        "method": HTTP_METHOD,
        "loadTestResultId": histories.current_id,
        "compareWithLoadTestResults": histories.previous_id,
    }
    for protocol, expected in (
        (None, [[120, 121], [80, 81]]),
        ("http", [[120, 121], [80, 81]]),
        ("grpc", [[600], [500]]),
        ("kafka", []),
    ):
        body = response_json(
            await api_client.get(
                "compares/compare-method-results-history-requests-per-second",
                params={**params, "protocol": protocol}
                if protocol is not None
                else params,
            )
        )
        assert [
            [point["metrics"]["requestsPerSecond"] for point in series["results"]]
            for series in body["compares"]
        ] == expected
