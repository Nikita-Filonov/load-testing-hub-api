from datetime import datetime, timedelta
from uuid import UUID

import pytest
from httpx2 import AsyncClient

from tests.fixtures.domain import START
from tests.fixtures.public_api import (
    GRPC_METHOD,
    HTTP_METHOD,
    Workload,
    create_run,
    create_scenario,
    response_json,
    write_history,
)

pytestmark = pytest.mark.integration


async def test_run_filters_pagination_and_previous_comparison_follow_the_page(
    api_client: AsyncClient, workload: Workload
) -> None:
    other = await create_scenario(
        client=api_client, service_id=workload.service_id, name="Other scenario"
    )
    await create_run(
        client=api_client,
        service_id=workload.service_id,
        scenario_id=other["id"],
        version="other",
    )
    scope = {
        "serviceId": workload.service_id,
        "scenarioId": workload.scenario_id,
        "limit": 1,
    }
    first = response_json(
        await api_client.get("load-test-results", params={**scope, "offset": 0})
    )
    second = response_json(
        await api_client.get("load-test-results", params={**scope, "offset": 1})
    )

    assert (first["limit"], first["offset"], first["total"]) == (1, 0, 2)
    assert [row["id"] for row in first["items"]] == [workload.current_id]
    assert first["items"][0]["compare"]["previousId"] is None
    both = response_json(
        await api_client.get("load-test-results", params={**scope, "limit": 2})
    )
    assert [row["id"] for row in both["items"]] == [
        workload.current_id,
        workload.previous_id,
    ]
    assert both["items"][0]["compare"]["previousId"] == workload.previous_id
    assert (second["offset"], second["total"]) == (1, 2)
    assert [row["id"] for row in second["items"]] == [workload.previous_id]

    empty_page = response_json(
        await api_client.get(
            "load-test-results", params={**scope, "limit": 0, "offset": 1}
        )
    )
    assert (empty_page["limit"], empty_page["offset"], empty_page["total"]) == (0, 1, 2)
    assert empty_page["items"] == []

    by_version = response_json(
        await api_client.get(
            "load-test-results",
            params={
                **scope,
                "triggerCIProjectVersion": "CHECKOUT-V2",
            },
        )
    )
    assert by_version["total"] == 1
    assert [row["id"] for row in by_version["items"]] == [workload.current_id]

    by_test_time = response_json(
        await api_client.get(
            "load-test-results",
            params={
                **scope,
                "startedAt": (START + timedelta(hours=1)).isoformat(),
                "finishedAt": (
                    workload.current_started_at + timedelta(minutes=2)
                ).isoformat(),
            },
        )
    )
    assert [row["id"] for row in by_test_time["items"]] == [workload.current_id]


async def test_run_details_comment_and_delete_preserve_the_other_run(
    api_client: AsyncClient, workload: Workload
) -> None:
    params = {"scenarioId": workload.scenario_id}
    details_path = f"load-test-results/details/{workload.current_id}"
    path = f"load-test-results/{workload.current_id}"
    details = response_json(await api_client.get(details_path, params=params))[
        "details"
    ]
    assert details["id"] == workload.current_id
    assert details["duration"] == 60
    assert details["triggerCIProjectVersion"] == "checkout-v2"
    assert details["compare"]["previousId"] == workload.previous_id
    assert details["averageResponseTime"] == 80

    updated = response_json(
        await api_client.patch(path, params=params, json={"comment": "Reviewed"})
    )["details"]
    assert updated["comment"] == "Reviewed"
    assert (
        response_json(await api_client.get(details_path, params=params))["details"]
        == updated
    )
    assert response_json(await api_client.delete(path)) is None

    runs = response_json(
        await api_client.get(
            "load-test-results", params={"serviceId": workload.service_id}
        )
    )
    assert [row["id"] for row in runs["items"]] == [workload.previous_id]
    assert response_json(
        await api_client.get(
            "method-results", params={"loadTestResultId": workload.current_id}
        )
    ) == {"results": []}


async def test_method_ingestion_and_details_keep_method_and_protocol(
    api_client: AsyncClient, workload: Workload
) -> None:
    data = response_json(
        await api_client.get(
            "method-results", params={"loadTestResultId": workload.current_id}
        )
    )
    rows = {row["method"]: row for row in data["results"]}
    assert set(rows) == {HTTP_METHOD, GRPC_METHOD}
    assert rows[HTTP_METHOD]["id"] == workload.current_method
    assert (rows[HTTP_METHOD]["protocol"], rows[GRPC_METHOD]["protocol"]) == (
        "http",
        "grpc",
    )
    assert rows[HTTP_METHOD]["requestsPerSecond"] == 120

    response = await api_client.get(
        f"method-results/details/{workload.current_method}",
        params={"scenarioId": workload.scenario_id},
    )
    details = response_json(response)["details"]
    assert details["method"] == HTTP_METHOD
    assert details["averageContentLength"] == 128
    previous = details["compare"]["compareWithPrevious"]
    assert set(previous) == {
        "method",
        "protocol",
        "compare",
        "highlight",
        "explanation",
    }
    assert previous["compare"] == 25


@pytest.mark.parametrize(
    ("resource", "parameter", "id_attribute"),
    [
        ("load-test-results-history", "loadTestResultId", "current_id"),
        ("method-results-history", "methodResultId", "current_method"),
    ],
)
async def test_uploaded_history_is_read_in_timestamp_order(
    api_client: AsyncClient,
    workload: Workload,
    resource: str,
    parameter: str,
    id_attribute: str,
) -> None:
    params = {parameter: getattr(workload, id_attribute)}
    assert response_json(await api_client.get(resource, params=params)) == {
        "results": []
    }
    await write_history(
        client=api_client,
        result_id=workload.current_id,
        method_id=workload.current_method,
        started_at=workload.current_started_at,
        rps=120,
    )

    rows = response_json(await api_client.get(resource, params=params))["results"]
    assert [row["requestsPerSecond"] for row in rows] == [120, 121, 122]
    assert [row["numberOfUsers"] for row in rows] == [5, 6, 7]
    assert [datetime.fromisoformat(row["datetime"]) for row in rows] == [
        workload.current_started_at + timedelta(seconds=15 * index)
        for index in range(3)
    ]


async def test_exception_list_and_details_stay_scoped_to_the_run(
    api_client: AsyncClient, workload: Workload
) -> None:
    item = {
        "message": "Connection timed out",
        "details": "GET /checkout",
        "numberOfExceptions": 3,
    }
    params = {"loadTestResultId": workload.current_id}
    assert (
        response_json(
            await api_client.post(
                "exception-results", json={**params, "results": [item]}
            )
        )
        is None
    )
    rows = response_json(await api_client.get("exception-results", params=params))[
        "results"
    ]
    assert len(rows) == 1
    row = rows[0]
    assert row == {"id": row["id"], "message": item["message"], "numberOfExceptions": 3}
    assert response_json(
        await api_client.get(f"exception-results/details/{row['id']}")
    ) == {"details": {"id": row["id"], **item}}
    assert response_json(
        await api_client.get(
            "exception-results", params={"loadTestResultId": workload.previous_id}
        )
    ) == {"results": []}


async def test_ratios_round_trip_nested_tasks_and_generated_ids(
    api_client: AsyncClient, workload: Workload
) -> None:
    path = f"ratio-results/{workload.current_id}"
    assert response_json(await api_client.get(path)) == {
        "ratioTotal": [],
        "ratioPerClass": [],
    }
    task = {"name": "get_checkout", "ratio": 1, "tasks": []}
    root = {"name": "checkout_user", "ratio": 1, "tasks": [task]}
    payload = {
        "loadTestResultId": workload.current_id,
        "ratioTotal": [root],
        "ratioPerClass": [root],
    }
    assert response_json(await api_client.post("ratio-results", json=payload)) is None

    result = response_json(await api_client.get(path))
    for field in ("ratioTotal", "ratioPerClass"):
        (row,) = result[field]
        (nested,) = row["tasks"]
        assert (row["name"], row["ratio"], nested["name"], nested["ratio"]) == (
            "CheckoutUser",
            1,
            "GetCheckout",
            1,
        )
        assert UUID(row["id"]).version == UUID(nested["id"]).version == 4
        assert nested["tasks"] == []

    assert response_json(await api_client.get(path)) == result
