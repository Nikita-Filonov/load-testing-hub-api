import pytest
from httpx2 import ASGITransport, AsyncClient

from main import app
from tests.fixtures.public_api import SCENARIO, SERVICE, response_json

pytestmark = pytest.mark.integration


@pytest.mark.parametrize(
    ("path", "params", "location", "error_type"),
    [
        ("services/not-an-id", {}, ["path", "service_id"], "int_parsing"),
        ("scenarios", {}, ["query", "serviceId"], "missing"),
        ("scenarios", {"service_id": 1}, ["query", "serviceId"], "missing"),
        (
            "methods",
            {"serviceId": 1, "endDatetime": "2026-09-27T11:00:00Z"},
            ["query", "startDatetime"],
            "missing",
        ),
        (
            "load-test-results",
            {"serviceId": 1, "offset": "many"},
            ["query", "offset"],
            "int_parsing",
        ),
        (
            "methods/details",
            {"method": "GET /checkout", "protocol": "unsupported"},
            ["query", "protocol"],
            "enum",
        ),
        (
            "compares/compare-result-with-results",
            {"loadTestResultId": 1, "compareWithLoadTestResults": "bad"},
            ["query", "compareWithLoadTestResults", 0],
            "int_parsing",
        ),
    ],
)
async def test_invalid_query_and_path_parameters_report_aliased_locations(
    api_client: AsyncClient,
    path: str,
    params: dict,
    location: list[str | int],
    error_type: str,
) -> None:
    errors = response_json(
        response=await api_client.get(path, params=params), status=422
    )["detail"]
    assert (location, error_type) in [(item["loc"], item["type"]) for item in errors]


@pytest.mark.parametrize(
    ("path", "payload", "location", "error_type"),
    [
        ("services", {**SERVICE, "url": "not a URL"}, ["body", "url"], "url_parsing"),
        (
            "scenarios",
            {**SCENARIO, "serviceId": 1, "tags": ["unsupported"]},
            ["body", "tags", 0],
            "enum",
        ),
        (
            "load-test-results-history",
            {"loadTestResultId": 1, "results": [{"datetime": "yesterday"}]},
            ["body", "results", 0, "datetime"],
            "datetime_from_date_parsing",
        ),
        (
            "exception-results",
            {
                "loadTestResultId": 1,
                "results": [{"message": "timeout", "details": "checkout"}],
            },
            ["body", "results", 0, "numberOfExceptions"],
            "missing",
        ),
    ],
)
async def test_invalid_json_bodies_return_validation_errors(
    api_client: AsyncClient,
    path: str,
    payload: dict,
    location: list[str | int],
    error_type: str,
) -> None:
    errors = response_json(
        response=await api_client.post(path, json=payload), status=422
    )["detail"]
    assert (location, error_type) in [(item["loc"], item["type"]) for item in errors]


@pytest.mark.parametrize(
    "path",
    [
        "services/999999",
        "scenarios/999999",
        "load-test-results/details/999999",
    ],
)
async def test_unknown_records_currently_produce_internal_error(
    api_client: AsyncClient, path: str
) -> None:
    # Characterize the response clients receive from the current application.
    async with AsyncClient(
        transport=ASGITransport(app=app, raise_app_exceptions=False),
        base_url=api_client.base_url,
    ) as client:
        response = await client.get(path)
    assert response.status_code == 500
    assert response.text == "Internal Server Error"
