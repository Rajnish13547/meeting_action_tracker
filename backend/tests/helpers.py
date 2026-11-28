"""Request helpers and direct store access for arranging and checking test data."""

from typing import Any

from fastapi.testclient import TestClient
from httpx2 import Response

from app.core.store import Store
from app.core.unit_of_work import UnitOfWork
from app.domain.status import TaskStatus
from app.repositories.task_repository import TaskRepository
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
    store: Store,
    meeting_id: int,
    assignee_id: int,
    title: str = "Prepare presentation",
    status: str = "TODO",
) -> int:
    with UnitOfWork(store).write():
        assignee = store.tables.people[assignee_id]
        task = TaskRepository(store).add(meeting_id, title, assignee, TaskStatus(status))
    return task.id


def row_counts(store: Store) -> tuple[int, int, int, int]:
    """(people, meetings, attendances, tasks)"""
    tables = store.tables
    attendances = sum(len(meeting.attendees) for meeting in tables.meetings.values())
    return len(tables.people), len(tables.meetings), attendances, len(tables.tasks)


def assert_error(response: Response, status: int, code: str, field: str | None = None) -> None:
    assert response.status_code == status, response.text
    error = response.json()["error"]
    assert set(error) == {"code", "message", "details"}
    assert error["code"] == code, error
    if field is not None:
        assert field in [detail["field"] for detail in error["details"]], error
