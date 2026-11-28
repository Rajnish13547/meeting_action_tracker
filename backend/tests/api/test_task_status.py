from itertools import product
from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx2 import Response
from sqlalchemy.orm import Session, sessionmaker

from tests.conftest import as_person
from tests.helpers import assert_error, create_meeting, insert_task, person_id

Factory = sessionmaker[Session]
STATUSES = ["TODO", "IN_PROGRESS", "COMPLETED"]


@pytest.fixture
def meeting(client: TestClient) -> dict[str, Any]:
    return create_meeting(client)  # Sheba created it; Sheba, Rahul, and John attend.


@pytest.fixture
def task_id(session_factory: Factory, meeting: dict[str, Any]) -> int:
    return insert_task(session_factory, meeting["id"], person_id(meeting, "Rahul"))


def set_status(client: TestClient, task_id: int, status: Any, actor: str = "Rahul") -> Response:
    return client.put(
        f"/api/tasks/{task_id}/status", json={"status": status}, headers=as_person(actor)
    )


def saved_task(client: TestClient, meeting: dict[str, Any]) -> dict[str, Any]:
    response = client.get(f"/api/meetings/{meeting['id']}", headers=as_person("Sheba"))
    task: dict[str, Any] = response.json()["tasks"][0]
    return task


@pytest.mark.parametrize(("start", "end"), list(product(STATUSES, STATUSES)))
def test_assignee_can_make_every_transition(
    client: TestClient, meeting: dict[str, Any], task_id: int, start: str, end: str
) -> None:
    assert set_status(client, task_id, start).status_code == 200

    response = set_status(client, task_id, end)

    assert response.status_code == 200, response.text
    assert response.json()["status"] == end
    assert response.json()["canChangeStatus"] is True
    # The creator sees the saved status.
    assert saved_task(client, meeting)["status"] == end


def test_assignee_is_recognised_by_the_name_rule(client: TestClient, task_id: int) -> None:
    assert set_status(client, task_id, "COMPLETED", actor="  rAhUl ").status_code == 200


def test_creator_can_change_a_task_assigned_to_themselves(
    client: TestClient, session_factory: Factory, meeting: dict[str, Any]
) -> None:
    own = insert_task(session_factory, meeting["id"], person_id(meeting, "Sheba"), "Own")

    assert set_status(client, own, "COMPLETED", actor="Sheba").status_code == 200


@pytest.mark.parametrize("actor", ["Sheba", "John", "Mallory"])
def test_nobody_else_can_change_the_status(
    client: TestClient, meeting: dict[str, Any], task_id: int, actor: str
) -> None:
    response = set_status(client, task_id, "COMPLETED", actor=actor)

    assert_error(response, 403, "NOT_TASK_ASSIGNEE")
    assert saved_task(client, meeting)["status"] == "TODO"


def test_former_assignee_is_rejected_after_reassignment(
    client: TestClient, meeting: dict[str, Any], task_id: int
) -> None:
    client.patch(
        f"/api/tasks/{task_id}",
        json={"assigneeId": person_id(meeting, "John")},
        headers=as_person("Sheba"),
    )

    assert_error(set_status(client, task_id, "COMPLETED"), 403, "NOT_TASK_ASSIGNEE")
    assert saved_task(client, meeting)["status"] == "TODO"
    assert set_status(client, task_id, "IN_PROGRESS", actor="John").status_code == 200


@pytest.mark.parametrize(
    "body",
    [
        {"status": "DONE"},
        {"status": "todo"},
        {"status": None},
        {"status": 1},
        {},
        {"status": "COMPLETED", "title": "Changed"},
        {"status": "COMPLETED", "assigneeId": 1},
    ],
)
def test_invalid_status_changes_nothing(
    client: TestClient, meeting: dict[str, Any], task_id: int, body: dict[str, Any]
) -> None:
    before = saved_task(client, meeting)

    response = client.put(f"/api/tasks/{task_id}/status", json=body, headers=as_person("Rahul"))

    assert_error(response, 422, "VALIDATION_ERROR")
    assert saved_task(client, meeting) == before


def test_missing_task(client: TestClient, task_id: int) -> None:
    assert_error(set_status(client, 999, "COMPLETED"), 404, "TASK_NOT_FOUND")
    assert_error(set_status(client, 999, "COMPLETED", actor="Mallory"), 404, "TASK_NOT_FOUND")


@pytest.mark.parametrize(
    ("headers", "code"),
    [({}, "NAME_REQUIRED"), ({"X-Person-Name": ""}, "NAME_REQUIRED")],
)
def test_changing_status_needs_a_name(
    client: TestClient,
    meeting: dict[str, Any],
    task_id: int,
    headers: dict[str, str],
    code: str,
) -> None:
    response = client.put(
        f"/api/tasks/{task_id}/status", json={"status": "COMPLETED"}, headers=headers
    )

    assert_error(response, 422, code)
    assert saved_task(client, meeting)["status"] == "TODO"
