from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx2 import Response
from sqlalchemy.orm import Session, sessionmaker

from tests.conftest import as_person
from tests.helpers import assert_error, create_meeting, insert_task, person_id, row_counts

Factory = sessionmaker[Session]


@pytest.fixture
def meeting(client: TestClient) -> dict[str, Any]:
    return create_meeting(client)  # Sheba created it; Sheba, Rahul, and John attend.


def add(client: TestClient, meeting: dict[str, Any], actor: str = "Sheba", **body: Any) -> Response:
    payload = {"title": "Prepare presentation", "assigneeId": person_id(meeting, "Rahul"), **body}
    return client.post(
        f"/api/meetings/{meeting['id']}/tasks", json=payload, headers=as_person(actor)
    )


def patch(client: TestClient, task_id: int, body: Any, actor: str = "Sheba") -> Response:
    return client.patch(f"/api/tasks/{task_id}", json=body, headers=as_person(actor))


def delete(client: TestClient, task_id: int, actor: str = "Sheba") -> Response:
    return client.delete(f"/api/tasks/{task_id}", headers=as_person(actor))


def tasks_of(client: TestClient, meeting: dict[str, Any]) -> list[dict[str, Any]]:
    response = client.get(f"/api/meetings/{meeting['id']}", headers=as_person("Sheba"))
    tasks: list[dict[str, Any]] = response.json()["tasks"]
    return tasks


def test_creator_adds_a_task_that_starts_as_to_do(
    client: TestClient, meeting: dict[str, Any]
) -> None:
    response = add(client, meeting, title="  Prepare presentation  ")

    assert response.status_code == 201, response.text
    body = response.json()
    assert body["title"] == "Prepare presentation"
    assert body["meetingId"] == meeting["id"]
    assert body["assignee"] == {"id": person_id(meeting, "Rahul"), "name": "Rahul"}
    assert body["status"] == "TODO"
    assert body["canChangeStatus"] is False
    assert [task["id"] for task in tasks_of(client, meeting)] == [body["id"]]


def test_creator_is_recognised_by_the_name_rule_and_may_assign_themselves(
    client: TestClient, meeting: dict[str, Any]
) -> None:
    response = add(client, meeting, actor="  sHEBA ", assigneeId=person_id(meeting, "Sheba"))

    assert response.status_code == 201
    assert response.json()["canChangeStatus"] is True


@pytest.mark.parametrize("actor", ["Rahul", "John", "Mallory"])
def test_only_the_creator_can_add_edit_or_delete(
    client: TestClient,
    session_factory: Factory,
    meeting: dict[str, Any],
    actor: str,
) -> None:
    task = add(client, meeting).json()
    before = tasks_of(client, meeting)
    counts = row_counts(session_factory)

    assert_error(add(client, meeting, actor=actor), 403, "NOT_MEETING_CREATOR")
    assert_error(
        patch(client, task["id"], {"title": "Changed"}, actor=actor), 403, "NOT_MEETING_CREATOR"
    )
    assert_error(delete(client, task["id"], actor=actor), 403, "NOT_MEETING_CREATOR")

    assert tasks_of(client, meeting) == before
    assert row_counts(session_factory) == counts


def test_assignee_must_attend_the_meeting(
    client: TestClient, session_factory: Factory, meeting: dict[str, Any]
) -> None:
    other = create_meeting(client, title="Other", attendees=["Priya"])
    outsider = person_id(other, "Priya")
    task = add(client, meeting).json()
    counts = row_counts(session_factory)

    for assignee in (outsider, 999_999):
        assert_error(
            add(client, meeting, assigneeId=assignee),
            422,
            "ASSIGNEE_NOT_ATTENDEE",
            "assigneeId",
        )
        assert_error(
            patch(client, task["id"], {"assigneeId": assignee, "title": "Changed"}),
            422,
            "ASSIGNEE_NOT_ATTENDEE",
            "assigneeId",
        )

    assert tasks_of(client, meeting) == [task]
    assert row_counts(session_factory) == counts


def test_creator_who_does_not_attend_can_manage_but_not_be_assigned(client: TestClient) -> None:
    meeting = create_meeting(client, actor="Sheba", attendees=["Rahul"])
    sheba_id = meeting["createdBy"]["id"]

    assert add(client, meeting).status_code == 201
    assert_error(add(client, meeting, assigneeId=sheba_id), 422, "ASSIGNEE_NOT_ATTENDEE")


@pytest.mark.parametrize(
    ("body", "field"),
    [
        ({"title": "   "}, "title"),
        ({"title": "x" * 201}, "title"),
        ({"title": "a\u0000b"}, "title"),
        ({"title": None}, "title"),
        ({"title": 7}, "title"),
        ({"assigneeId": None}, "assigneeId"),
        ({"assigneeId": "2"}, "assigneeId"),
        ({"assigneeId": True}, "assigneeId"),
        ({"assigneeId": 0}, "assigneeId"),
        ({"assigneeId": 2**63}, "assigneeId"),
        ({"status": "COMPLETED"}, "status"),
        ({"meetingId": 99}, "meetingId"),
    ],
)
def test_invalid_new_task_is_rejected(
    client: TestClient,
    session_factory: Factory,
    meeting: dict[str, Any],
    body: dict[str, Any],
    field: str,
) -> None:
    counts = row_counts(session_factory)

    assert_error(add(client, meeting, **body), 422, "VALIDATION_ERROR", field)
    assert row_counts(session_factory) == counts


@pytest.mark.parametrize("missing", ["title", "assigneeId"])
def test_new_task_needs_a_title_and_one_assignee(
    client: TestClient, meeting: dict[str, Any], missing: str
) -> None:
    payload = {"title": "T", "assigneeId": person_id(meeting, "Rahul")}
    del payload[missing]

    response = client.post(
        f"/api/meetings/{meeting['id']}/tasks", json=payload, headers=as_person("Sheba")
    )

    assert_error(response, 422, "VALIDATION_ERROR", missing)


def test_title_special_characters_are_saved_intact(
    client: TestClient, meeting: dict[str, Any]
) -> None:
    title = "<script>alert('x')</script> & \"quotes\" — रिपोर्ट"

    assert add(client, meeting, title=title).json()["title"] == title
    assert tasks_of(client, meeting)[0]["title"] == title


@pytest.mark.parametrize(
    "change", [{"title": "New title"}, {"assignee": "John"}, {"title": "New", "assignee": "John"}]
)
def test_editing_keeps_the_status_and_meeting(
    client: TestClient,
    session_factory: Factory,
    meeting: dict[str, Any],
    change: dict[str, str],
) -> None:
    task_id = insert_task(
        session_factory, meeting["id"], person_id(meeting, "Rahul"), "Old", "COMPLETED"
    )
    body: dict[str, Any] = {}
    if "title" in change:
        body["title"] = change["title"]
    if "assignee" in change:
        body["assigneeId"] = person_id(meeting, change["assignee"])

    response = patch(client, task_id, body)

    assert response.status_code == 200, response.text
    saved = tasks_of(client, meeting)[0]
    assert saved == response.json()
    assert saved["title"] == change.get("title", "Old")
    assert saved["assignee"]["name"] == change.get("assignee", "Rahul")
    assert saved["status"] == "COMPLETED"
    assert saved["meetingId"] == meeting["id"]


@pytest.mark.parametrize(
    "body",
    [
        {},
        {"title": None},
        {"assigneeId": None},
        {"title": "ok", "assigneeId": None},
        {"title": "  "},
        {"title": "x" * 201},
        {"status": "COMPLETED"},
        {"title": "ok", "status": "COMPLETED"},
        {"meetingId": 2},
        [],
    ],
)
def test_invalid_edit_changes_nothing(
    client: TestClient, meeting: dict[str, Any], body: Any
) -> None:
    task = add(client, meeting).json()

    assert_error(patch(client, task["id"], body), 422, "VALIDATION_ERROR")
    assert tasks_of(client, meeting) == [task]


def test_creator_deletes_a_task(client: TestClient, meeting: dict[str, Any]) -> None:
    first = add(client, meeting, title="First").json()
    second = add(client, meeting, title="Second").json()

    response = delete(client, second["id"])

    assert response.status_code == 204
    assert response.content == b""
    assert tasks_of(client, meeting) == [first]
    assert_error(delete(client, second["id"]), 404, "TASK_NOT_FOUND")
    assert_error(patch(client, second["id"], {"title": "x"}), 404, "TASK_NOT_FOUND")
    # A deleted ID is not reused, so a stale screen cannot act on a newer task.
    assert add(client, meeting, title="Third").json()["id"] > second["id"]


def test_missing_record_is_reported_before_permission_and_input(
    client: TestClient, meeting: dict[str, Any]
) -> None:
    task = add(client, meeting).json()
    missing = {**meeting, "id": 999}

    assert_error(add(client, missing, actor="Mallory", title=" "), 404, "MEETING_NOT_FOUND")
    assert_error(patch(client, 999, {"title": " "}, actor="Mallory"), 404, "TASK_NOT_FOUND")
    assert_error(delete(client, 999, actor="Mallory"), 404, "TASK_NOT_FOUND")
    assert_error(
        patch(client, task["id"], {"assigneeId": 999}, actor="Mallory"),
        403,
        "NOT_MEETING_CREATOR",
    )
    assert_error(add(client, meeting, actor="Mallory", title=" "), 403, "NOT_MEETING_CREATOR")


@pytest.mark.parametrize(
    ("headers", "code"), [({}, "NAME_REQUIRED"), ({"X-Person-Name": " "}, "NAME_REQUIRED")]
)
def test_task_changes_need_a_name(
    client: TestClient,
    meeting: dict[str, Any],
    headers: dict[str, str],
    code: str,
) -> None:
    task = add(client, meeting).json()
    body = {"title": "T", "assigneeId": person_id(meeting, "Rahul")}

    for method, url, payload in [
        ("POST", f"/api/meetings/{meeting['id']}/tasks", body),
        ("PATCH", f"/api/tasks/{task['id']}", {"title": "T"}),
        ("DELETE", f"/api/tasks/{task['id']}", None),
    ]:
        assert_error(client.request(method, url, json=payload, headers=headers), 422, code)
    assert tasks_of(client, meeting) == [task]


@pytest.mark.parametrize("task_id", ["0", "abc", str(2**63)])
def test_invalid_task_id(client: TestClient, task_id: str) -> None:
    response = client.delete(f"/api/tasks/{task_id}", headers=as_person("Sheba"))

    assert_error(response, 422, "VALIDATION_ERROR")
