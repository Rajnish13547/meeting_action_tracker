from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx2 import Response
from sqlalchemy.orm import Session, sessionmaker

from tests.helpers import assert_error, row_counts


def enter(client: TestClient, name: str) -> Response:
    return client.post("/api/people", json={"name": name})


def test_new_name_is_recorded(client: TestClient) -> None:
    response = enter(client, "  Sheba  ")

    assert response.status_code == 201
    assert response.json() == {"id": 1, "name": "Sheba"}


@pytest.mark.parametrize("spelling", ["rahul", "  RAHUL ", "Rahul"])
def test_known_name_returns_the_first_saved_spelling(
    client: TestClient, session_factory: sessionmaker[Session], spelling: str
) -> None:
    first = enter(client, "Rahul").json()

    response = enter(client, spelling)

    assert response.status_code == 200
    assert response.json() == first
    assert row_counts(session_factory)[0] == 1


def test_repeated_spaces_match(client: TestClient) -> None:
    first = enter(client, "Mary Ann").json()

    assert enter(client, "mary    ann").json() == first


@pytest.mark.parametrize("name", ["Zoë O'Brien", "रवि कुमार", '<b>Bob</b> & "Co"', "100% Pat"])
def test_special_characters_are_saved_intact(client: TestClient, name: str) -> None:
    assert enter(client, name).json()["name"] == name
    assert enter(client, name).json()["name"] == name


@pytest.mark.parametrize(
    ("name", "code"),
    [
        ("", "NAME_REQUIRED"),
        ("    ", "NAME_REQUIRED"),
        ("x" * 51, "INVALID_NAME"),
        ("Bo\x00b", "INVALID_NAME"),
    ],
)
def test_bad_name_is_rejected_and_nothing_saved(
    client: TestClient, session_factory: sessionmaker[Session], name: str, code: str
) -> None:
    assert_error(enter(client, name), 422, code, "name")
    assert row_counts(session_factory) == (0, 0, 0, 0)


@pytest.mark.parametrize(
    "payload", [{}, {"name": 5}, {"name": None}, {"name": "A", "role": "admin"}]
)
def test_bad_request_shape_is_rejected(
    client: TestClient, session_factory: sessionmaker[Session], payload: dict[str, Any]
) -> None:
    assert_error(client.post("/api/people", json=payload), 422, "VALIDATION_ERROR")
    assert row_counts(session_factory) == (0, 0, 0, 0)


def test_malformed_json_is_rejected(client: TestClient) -> None:
    response = client.post(
        "/api/people", content="{not json", headers={"Content-Type": "application/json"}
    )

    assert_error(response, 422, "VALIDATION_ERROR")
