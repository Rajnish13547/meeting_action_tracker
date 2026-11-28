from collections.abc import Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx2 import Response


def assert_error(response: Response, status: int, code: str) -> None:
    assert response.status_code == status, response.text
    body = response.json()
    assert set(body) == {"error"}
    assert set(body["error"]) == {"code", "message", "details"}
    assert body["error"]["code"] == code


@pytest.fixture
def failing_client(app: FastAPI) -> Iterator[TestClient]:
    def unexpected() -> None:
        raise RuntimeError("secret internal detail")

    app.add_api_route("/api/test-only/unexpected", unexpected)
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client


def test_unknown_route(failing_client: TestClient) -> None:
    assert_error(failing_client.get("/api/nothing"), 404, "NOT_FOUND")


def test_wrong_method(failing_client: TestClient) -> None:
    assert_error(failing_client.delete("/api/test-only/unexpected"), 405, "METHOD_NOT_ALLOWED")


def test_unexpected_error_hides_detail(failing_client: TestClient) -> None:
    response = failing_client.get("/api/test-only/unexpected")
    assert_error(response, 500, "INTERNAL_ERROR")
    assert "secret" not in response.text
