from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from tests.conftest import as_person
from tests.helpers import assert_error, create_meeting, insert_task, person_id, row_counts

VALID: dict[str, Any] = {"title": "Plan", "date": "2026-09-10", "attendees": ["Rahul"]}


def names(meeting: dict[str, Any]) -> list[str]:
    return [person["name"] for person in meeting["attendees"]]


def test_create_returns_the_saved_meeting(client: TestClient) -> None:
    response = client.post(
        "/api/meetings",
        json={
            "title": "  Project Discussion  ",
            "date": "2026-09-10",
            "attendees": ["Sheba", "Rahul", "John"],
        },
        headers=as_person("Sheba"),
    )

    assert response.status_code == 201, response.text
    body = response.json()
    assert response.headers["Location"] == f"/api/meetings/{body['id']}"
    assert body["title"] == "Project Discussion"
    assert body["date"] == "2026-09-10"
    assert body["createdBy"]["name"] == "Sheba"
    assert names(body) == ["Sheba", "Rahul", "John"]
    assert body["tasks"] == []
    assert body["taskCount"] == 0
    assert body["canManageTasks"] is True
    saved = client.get(f"/api/meetings/{body['id']}", headers=as_person("Sheba")).json()
    assert saved == body


def test_anyone_with_a_name_can_create(client: TestClient) -> None:
    meeting = create_meeting(client, actor="Newcomer", attendees=["Newcomer"])

    assert meeting["createdBy"]["name"] == "Newcomer"


def test_blank_and_duplicate_attendees_are_ignored(client: TestClient) -> None:
    meeting = create_meeting(
        client, attendees=["Sheba", " sheba ", "", "   ", "Rahul", "RAHUL", "Mary  Ann"]
    )

    assert names(meeting) == ["Sheba", "Rahul", "Mary Ann"]


@pytest.mark.parametrize("attendees", [[], ["", "  "]])
def test_creator_is_the_only_attendee_when_none_listed(
    client: TestClient, attendees: list[str]
) -> None:
    assert names(create_meeting(client, attendees=attendees)) == ["Sheba"]


def test_attendees_may_be_omitted(client: TestClient) -> None:
    response = client.post(
        "/api/meetings",
        json={"title": "Solo", "date": "2026-09-10"},
        headers=as_person("Sheba"),
    )

    assert response.status_code == 201
    assert names(response.json()) == ["Sheba"]


def test_creator_who_removed_themselves_stays_off_the_list(client: TestClient) -> None:
    meeting = create_meeting(client, actor="Sheba", attendees=["Rahul"])

    assert names(meeting) == ["Rahul"]
    assert meeting["createdBy"]["name"] == "Sheba"
    assert meeting["canManageTasks"] is True


def test_first_saved_spelling_is_used_everywhere(client: TestClient) -> None:
    client.post("/api/people", json={"name": "Rahul"})

    meeting = create_meeting(client, actor="sheba", attendees=["rahul", "SHEBA"])

    assert names(meeting) == ["Rahul", "sheba"]
    assert meeting["createdBy"]["name"] == "sheba"


@pytest.mark.parametrize(
    ("changes", "code", "field"),
    [
        ({"title": None}, "VALIDATION_ERROR", "title"),
        ({"title": "   "}, "VALIDATION_ERROR", "title"),
        ({"title": "x" * 121}, "VALIDATION_ERROR", "title"),
        ({"date": None}, "VALIDATION_ERROR", "date"),
        ({"date": "10-09-2026"}, "VALIDATION_ERROR", "date"),
        ({"date": "2026-02-30"}, "VALIDATION_ERROR", "date"),
        ({"date": "2026-09-10T00:00:00"}, "VALIDATION_ERROR", "date"),
        ({"date": 1789000000}, "VALIDATION_ERROR", "date"),
        ({"attendees": "Rahul"}, "VALIDATION_ERROR", "attendees"),
        ({"attendees": ["Rahul", "x" * 51]}, "INVALID_NAME", "attendees"),
        ({"createdBy": "Mallory"}, "VALIDATION_ERROR", "createdBy"),
    ],
)
def test_invalid_meeting_is_rejected_and_nothing_saved(
    client: TestClient,
    session_factory: sessionmaker[Session],
    changes: dict[str, Any],
    code: str,
    field: str,
) -> None:
    payload = {key: value for key, value in {**VALID, **changes}.items() if value is not None}

    response = client.post("/api/meetings", json=payload, headers=as_person("Sheba"))

    assert_error(response, 422, code, field)
    assert row_counts(session_factory) == (0, 0, 0, 0)


@pytest.mark.parametrize(
    ("headers", "code"),
    [
        ({}, "NAME_REQUIRED"),
        ({"X-Person-Name": ""}, "NAME_REQUIRED"),
        ({"X-Person-Name": "%20%20"}, "NAME_REQUIRED"),
        ({"X-Person-Name": "%FF"}, "INVALID_NAME"),
        ({"X-Person-Name": "x" * 51}, "INVALID_NAME"),
    ],
)
@pytest.mark.parametrize(
    ("method", "url"),
    [
        ("GET", "/api/meetings?from=2026-09-01&to=2026-09-30"),
        ("GET", "/api/meetings/1"),
        ("POST", "/api/meetings"),
    ],
)
def test_every_meeting_operation_needs_a_valid_name(
    client: TestClient,
    session_factory: sessionmaker[Session],
    method: str,
    url: str,
    headers: dict[str, str],
    code: str,
) -> None:
    body = VALID if method == "POST" else None

    assert_error(client.request(method, url, json=body, headers=headers), 422, code)
    assert row_counts(session_factory) == (0, 0, 0, 0)


@pytest.mark.parametrize(
    ("viewer", "can_manage"), [("Sheba", True), (" sheba ", True), ("Rahul", False), ("X", False)]
)
def test_everyone_can_open_a_meeting(
    client: TestClient,
    session_factory: sessionmaker[Session],
    viewer: str,
    can_manage: bool,
) -> None:
    meeting = create_meeting(client)
    insert_task(session_factory, meeting["id"], person_id(meeting, "Rahul"))

    body = client.get(f"/api/meetings/{meeting['id']}", headers=as_person(viewer)).json()

    assert body["canManageTasks"] is can_manage
    assert body["taskCount"] == 1
    task = body["tasks"][0]
    assert task["title"] == "Prepare presentation"
    assert task["assignee"]["name"] == "Rahul"
    assert task["status"] == "TODO"
    assert task["canChangeStatus"] is (viewer == "Rahul")


def test_reading_does_not_record_people(
    client: TestClient, session_factory: sessionmaker[Session]
) -> None:
    create_meeting(client)
    before = row_counts(session_factory)

    client.get("/api/meetings/1", headers=as_person("Stranger"))
    client.get("/api/meetings?from=2026-09-01&to=2026-09-30", headers=as_person("Stranger"))

    assert row_counts(session_factory) == before


def test_missing_meeting(client: TestClient) -> None:
    response = client.get("/api/meetings/999", headers=as_person("Sheba"))

    assert_error(response, 404, "MEETING_NOT_FOUND")


@pytest.mark.parametrize("meeting_id", ["0", "-1", "abc", str(2**63)])
def test_invalid_meeting_id(client: TestClient, meeting_id: str) -> None:
    response = client.get(f"/api/meetings/{meeting_id}", headers=as_person("Sheba"))

    assert_error(response, 422, "VALIDATION_ERROR")


def test_calendar_lists_every_meeting_in_range(
    client: TestClient, session_factory: sessionmaker[Session]
) -> None:
    create_meeting(client, title="Before", date="2026-08-31")
    last = create_meeting(client, title="Last day", date="2026-09-30")
    first = create_meeting(client, title="First day", date="2026-09-01", actor="John")
    second = create_meeting(client, title="Same day", date="2026-09-01", attendees=["John"])
    create_meeting(client, title="After", date="2026-10-01")
    insert_task(session_factory, last["id"], person_id(last, "John"), "A")
    insert_task(session_factory, last["id"], person_id(last, "Rahul"), "B")

    response = client.get(
        "/api/meetings?from=2026-09-01&to=2026-09-30", headers=as_person("Stranger")
    )

    assert response.status_code == 200
    items = response.json()["items"]
    assert [item["id"] for item in items] == [first["id"], second["id"], last["id"]]
    assert [item["taskCount"] for item in items] == [0, 0, 2]
    assert items[0] == {
        "id": first["id"],
        "title": "First day",
        "date": "2026-09-01",
        "createdBy": first["createdBy"],
        "taskCount": 0,
    }


def test_calendar_can_be_empty(client: TestClient) -> None:
    response = client.get("/api/meetings?from=2026-09-01&to=2026-09-30", headers=as_person("A"))

    assert response.json() == {"items": []}


@pytest.mark.parametrize(
    ("query", "code"),
    [
        ("from=2026-09-30&to=2026-09-01", "INVALID_DATE_RANGE"),
        ("to=2026-09-30", "VALIDATION_ERROR"),
        ("from=2026-09-01", "VALIDATION_ERROR"),
        ("from=yesterday&to=2026-09-30", "VALIDATION_ERROR"),
        ("from=2026-09-01T00:00:00&to=2026-09-30", "VALIDATION_ERROR"),
    ],
)
def test_calendar_range_is_validated(client: TestClient, query: str, code: str) -> None:
    assert_error(client.get(f"/api/meetings?{query}", headers=as_person("Sheba")), 422, code)
