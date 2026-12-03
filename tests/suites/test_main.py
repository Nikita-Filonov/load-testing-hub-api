from types import SimpleNamespace

from fastapi.testclient import TestClient

from infrastructure.postgres.repositories.services import get_services_repository
from main import app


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


def test_postgres_pool_is_disposed_when_application_stops(monkeypatch) -> None:
    from unittest.mock import AsyncMock, Mock

    database = SimpleNamespace(dispose=AsyncMock())
    create_database = Mock(return_value=database)
    monkeypatch.setattr("main.create_postgres_database", create_database)

    with TestClient(app):
        assert app.state.postgres is database
        database.dispose.assert_not_awaited()

    create_database.assert_called_once()
    database.dispose.assert_awaited_once()
