"""Request helpers and direct database access for arranging and checking test data."""

from typing import Any

from fastapi.testclient import TestClient
from httpx2 import Response
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.models import Attendance, Meeting, Person, Task
from tests.conftest import as_person


def create_meeting(
    client: TestClient,
    actor: str = "Sheba",
    title: str = "Project Discussion",
    date: str = "2026-09-10",
    attendees: list[str] | None = None,
) -> dict[str, Any]:
    names = ["Sheba", "Rahul", "John"] if attendees is None else attendees
    response = client.post(
        "/api/meetings",
        json={"title": title, "date": date, "attendees": names},
        headers=as_person(actor),
    )
    assert response.status_code == 201, response.text
    body: dict[str, Any] = response.json()
    return body


def person_id(meeting: dict[str, Any], name: str) -> int:
    return next(int(person["id"]) for person in meeting["attendees"] if person["name"] == name)


def insert_task(
    factory: sessionmaker[Session],
    meeting_id: int,
    assignee_id: int,
    title: str = "Prepare presentation",
    status: str = "TODO",
) -> int:
    with factory() as session:
        task = Task(meeting_id=meeting_id, assignee_id=assignee_id, title=title, status=status)
        session.add(task)
        session.commit()
        return task.id


def row_counts(factory: sessionmaker[Session]) -> tuple[int, int, int, int]:
    """(people, meetings, attendances, tasks)"""
    with factory() as session:
        counts = [
            session.scalar(select(func.count()).select_from(model)) or 0
            for model in (Person, Meeting, Attendance, Task)
        ]
    return counts[0], counts[1], counts[2], counts[3]


def assert_error(response: Response, status: int, code: str, field: str | None = None) -> None:
    assert response.status_code == status, response.text
    error = response.json()["error"]
    assert set(error) == {"code", "message", "details"}
    assert error["code"] == code, error
    if field is not None:
        assert field in [detail["field"] for detail in error["details"]], error
