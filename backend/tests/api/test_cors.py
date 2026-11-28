"""A deployed frontend on another address may call the API; others may not."""

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app

FRONTEND = "https://mat.example.app"


def preflight(client: TestClient, origin: str, method: str) -> dict[str, str]:
    response = client.options(
        "/api/tasks/1",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": method,
            "Access-Control-Request-Headers": "content-type,x-person-name",
        },
    )
    return dict(response.headers)


@pytest.mark.parametrize("method", ["GET", "POST", "PUT", "PATCH", "DELETE"])
def test_allowed_frontend_can_use_every_method_and_the_name_header(method: str) -> None:
    # A trailing slash and extra spaces in the setting are forgiven.
    settings = Settings(cors_origins=f" {FRONTEND}/ , https://other.example.app")
    with TestClient(create_app(settings)) as client:
        headers = preflight(client, FRONTEND, method)

    assert headers["access-control-allow-origin"] == FRONTEND
    assert method in headers["access-control-allow-methods"]
    assert "x-person-name" in headers["access-control-allow-headers"].lower()


def test_errors_are_readable_by_the_allowed_frontend() -> None:
    with TestClient(create_app(Settings(cors_origins=FRONTEND))) as client:
        response = client.get("/api/my-tasks", headers={"Origin": FRONTEND})

    assert response.status_code == 422
    assert response.headers["access-control-allow-origin"] == FRONTEND


@pytest.mark.parametrize("configured", ["", FRONTEND])
def test_other_origins_are_not_allowed(configured: str) -> None:
    with TestClient(create_app(Settings(cors_origins=configured))) as client:
        headers = preflight(client, "https://elsewhere.example.com", "GET")

    assert "access-control-allow-origin" not in headers
