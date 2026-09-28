from types import SimpleNamespace

from fastapi.testclient import TestClient

from main import app
from services.postgres.repositories.services import get_services_repository


def test_openapi_and_documentation_are_available(client: TestClient) -> None:
    response = client.get("/openapi.json")
    docs = client.get("/docs")

    assert response.status_code == 200
    assert "/api/v1/services" in response.json()["paths"]
    assert docs.status_code == 200
    assert "Load testing hub API" in docs.text


def test_services_route_serializes_repository_results_without_database(
    client: TestClient,
    services_repository: SimpleNamespace,
) -> None:
    app.dependency_overrides[get_services_repository] = lambda: services_repository
    response = client.get("/api/v1/services")

    assert response.status_code == 200
    assert response.json() == {
        "services": [
            {
                "id": 7,
                "url": "https://service.example.com/",
                "name": "Example service",
                "numberOfScenarios": 2,
                "numberOfLoadTestResults": 5,
            }
        ]
    }
    services_repository.filter.assert_awaited_once_with()
