from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from tests.conftest import as_person
from tests.helpers import assert_error, create_meeting, insert_task, person_id, row_counts

Factory = sessionmaker[Session]
TODAY = "2026-09-15"


def previous(client: TestClient, actor: str, before: str = TODAY) -> list[dict[str, Any]]:
    response = client.get(f"/api/previous-meetings?before={before}", headers=as_person(actor))
    assert response.status_code == 200, response.text
    items: list[dict[str, Any]] = response.json()["items"]
    return items


def titles(items: list[dict[str, Any]]) -> list[str]:
    return [item["title"] for item in items]


@pytest.fixture
def meetings(client: TestClient) -> dict[str, dict[str, Any]]:
    cases = [
        ("Long ago", "Sheba", "2026-08-28", ["Sheba", "Rahul"]),
        ("Yesterday", "Sheba", "2026-09-14", ["Rahul"]),  # creator does not attend
        ("Same day A", "John", "2026-09-07", ["Sheba", "John"]),
        ("Same day B", "Sheba", "2026-09-07", ["Sheba"]),
        ("Today", "Sheba", TODAY, ["Sheba"]),
        ("Future", "Sheba", "2026-09-16", ["Sheba"]),
        ("Not Sheba's", "John", "2026-09-01", ["John", "Rahul"]),
    ]
    return {
        title: create_meeting(client, actor=actor, title=title, date=day, attendees=attendees)
        for title, actor, day, attendees in cases
    }


def test_lists_past_meetings_attended_or_created_newest_first(
    client: TestClient, meetings: dict[str, dict[str, Any]]
) -> None:
    assert titles(previous(client, "Sheba")) == [
        "Yesterday",
        "Same day B",
        "Same day A",
        "Long ago",
    ]


def test_attendees_keep_access_to_their_previous_meetings(
    client: TestClient, meetings: dict[str, dict[str, Any]]
) -> None:
    assert titles(previous(client, "rahul")) == ["Yesterday", "Not Sheba's", "Long ago"]


def test_each_entry_has_its_details_and_task_count(
    client: TestClient, session_factory: Factory, meetings: dict[str, dict[str, Any]]
) -> None:
    meeting = meetings["Long ago"]
    for title in ["A", "B", "C"]:
        insert_task(session_factory, meeting["id"], person_id(meeting, "Rahul"), title)

    items = previous(client, "Sheba")

    assert items[-1] == {
        "id": meeting["id"],
        "title": "Long ago",
        "date": "2026-08-28",
        "createdBy": meeting["createdBy"],
        "taskCount": 3,
    }
    assert [item["taskCount"] for item in items] == [0, 0, 0, 3]


def test_a_meeting_appears_from_the_day_after_its_date(
    client: TestClient, meetings: dict[str, dict[str, Any]]
) -> None:
    assert "Today" not in titles(previous(client, "Sheba"))
    assert titles(previous(client, "Sheba", "2026-09-16"))[0] == "Today"


def test_empty_for_an_unknown_name_and_records_nobody(
    client: TestClient, session_factory: Factory, meetings: dict[str, dict[str, Any]]
) -> None:
    before = row_counts(session_factory)

    assert previous(client, "Stranger") == []
    assert row_counts(session_factory) == before


@pytest.mark.parametrize(
    "query",
    ["", "?before=", "?before=today", "?before=2026-09-15T00:00:00", "?before=2026-02-30"],
)
def test_invalid_or_missing_date(client: TestClient, query: str) -> None:
    response = client.get(f"/api/previous-meetings{query}", headers=as_person("Sheba"))

    assert_error(response, 422, "VALIDATION_ERROR", "before")


@pytest.mark.parametrize(
    ("headers", "code"),
    [({}, "NAME_REQUIRED"), ({"X-Person-Name": " "}, "NAME_REQUIRED")],
)
def test_needs_a_name(client: TestClient, headers: dict[str, str], code: str) -> None:
    response = client.get(f"/api/previous-meetings?before={TODAY}", headers=headers)

    assert_error(response, 422, code)
