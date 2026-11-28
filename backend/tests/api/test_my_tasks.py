from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from tests.conftest import as_person
from tests.helpers import assert_error, create_meeting, insert_task, person_id, row_counts

Factory = sessionmaker[Session]


def my_tasks(client: TestClient, actor: str) -> list[dict[str, Any]]:
    response = client.get("/api/my-tasks", headers=as_person(actor))
    assert response.status_code == 200, response.text
    items: list[dict[str, Any]] = response.json()["items"]
    return items


@pytest.fixture
def two_meetings(
    client: TestClient, session_factory: Factory
) -> tuple[dict[str, Any], dict[str, Any]]:
    later = create_meeting(client, title="Later", date="2026-09-20")
    earlier = create_meeting(client, actor="John", title="Earlier", date="2026-09-01")
    for meeting, name, title, status in [
        (later, "Rahul", "Later one", "TODO"),
        (later, "Sheba", "Not Rahul's", "TODO"),
        (earlier, "Rahul", "Earlier one", "COMPLETED"),
        (later, "Rahul", "Later two", "IN_PROGRESS"),
        (earlier, "John", "Also not Rahul's", "TODO"),
    ]:
        insert_task(session_factory, meeting["id"], person_id(meeting, name), title, status)
    return later, earlier


def test_shows_all_own_tasks_across_meetings_and_no_others(
    client: TestClient, two_meetings: tuple[dict[str, Any], dict[str, Any]]
) -> None:
    later, earlier = two_meetings

    items = my_tasks(client, "Rahul")

    # Ordered by meeting date, then task.
    assert [item["title"] for item in items] == ["Earlier one", "Later one", "Later two"]
    assert items[0] == {
        "id": items[0]["id"],
        "meetingId": earlier["id"],
        "meetingTitle": "Earlier",
        "meetingDate": "2026-09-01",
        "title": "Earlier one",
        "assignee": {"id": person_id(later, "Rahul"), "name": "Rahul"},
        "status": "COMPLETED",
        "canChangeStatus": True,
    }
    assert all(item["assignee"]["name"] == "Rahul" for item in items)


def test_matches_the_person_by_the_name_rule(
    client: TestClient, two_meetings: tuple[dict[str, Any], dict[str, Any]]
) -> None:
    assert my_tasks(client, "  raHUL  ") == my_tasks(client, "Rahul")


def test_non_latin_names_work(client: TestClient, session_factory: Factory) -> None:
    meeting = create_meeting(client, attendees=["रवि कुमार"])
    insert_task(session_factory, meeting["id"], person_id(meeting, "रवि कुमार"), "काम")

    assert [item["title"] for item in my_tasks(client, "रवि  कुमार")] == ["काम"]


def test_follows_reassignment_and_deletion(
    client: TestClient, two_meetings: tuple[dict[str, Any], dict[str, Any]]
) -> None:
    later, _ = two_meetings
    first, second = (item["id"] for item in my_tasks(client, "Rahul")[1:])

    client.patch(
        f"/api/tasks/{first}",
        json={"assigneeId": person_id(later, "John")},
        headers=as_person("Sheba"),
    )
    client.delete(f"/api/tasks/{second}", headers=as_person("Sheba"))

    assert [item["title"] for item in my_tasks(client, "Rahul")] == ["Earlier one"]


def test_unknown_name_has_no_tasks_and_reading_records_nobody(
    client: TestClient,
    session_factory: Factory,
    two_meetings: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    before = row_counts(session_factory)

    assert my_tasks(client, "Stranger") == []
    assert row_counts(session_factory) == before


def test_another_persons_tasks_cannot_be_requested(
    client: TestClient, two_meetings: tuple[dict[str, Any], dict[str, Any]]
) -> None:
    response = client.get("/api/my-tasks?person=Sheba&assigneeId=1", headers=as_person("Rahul"))

    assert {item["assignee"]["name"] for item in response.json()["items"]} == {"Rahul"}


@pytest.mark.parametrize(
    ("headers", "code"),
    [
        ({}, "NAME_REQUIRED"),
        ({"X-Person-Name": ""}, "NAME_REQUIRED"),
        ({"X-Person-Name": "%20"}, "NAME_REQUIRED"),
        ({"X-Person-Name": "x" * 51}, "INVALID_NAME"),
        ({"X-Person-Name": "%C3%28"}, "INVALID_NAME"),
        ({"X-Person-Name": "Bo%00b"}, "INVALID_NAME"),
    ],
)
def test_failure_without_a_valid_name(
    client: TestClient, headers: dict[str, str], code: str
) -> None:
    assert_error(client.get("/api/my-tasks", headers=headers), 422, code)
