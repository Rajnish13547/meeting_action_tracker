"""Business rules are enforced by the services themselves (constitution principle VIII).

These tests call services directly, so no request model or header handling stands in front.
"""

from collections.abc import Callable, Iterator
from datetime import date
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.core.errors import DomainError
from app.core.unit_of_work import UnitOfWork
from app.repositories.meeting_repository import MeetingRepository
from app.repositories.person_repository import PersonRepository
from app.repositories.task_repository import TaskRepository
from app.services.meeting_service import MeetingService
from app.services.person_service import PersonService
from app.services.task_service import TaskService
from tests.helpers import create_meeting, insert_task, person_id, row_counts

Services = tuple[PersonService, MeetingService, TaskService]
Call = Callable[[Services, int], Any]
DAY = date(2026, 9, 10)


@pytest.fixture
def services(session_factory: sessionmaker[Session]) -> Iterator[Services]:
    with session_factory() as session:
        unit = UnitOfWork(session)
        meetings, people = MeetingRepository(session), PersonRepository(session)
        yield (
            PersonService(people, unit),
            MeetingService(meetings, people, unit),
            TaskService(TaskRepository(session), meetings, unit),
        )


@pytest.fixture
def task_id(client: TestClient, session_factory: sessionmaker[Session]) -> int:
    meeting = create_meeting(client)
    return insert_task(session_factory, meeting["id"], person_id(meeting, "Rahul"))


@pytest.mark.parametrize("name", [None, "", "   "])
@pytest.mark.parametrize(
    "call",
    [
        lambda s, task, name: s[0].enter(name),
        lambda s, task, name: s[1].create(name, "T", DAY, []),
        lambda s, task, name: s[1].get(name, 1),
        lambda s, task, name: s[1].list_between(name, DAY, DAY),
        lambda s, task, name: s[1].list_previous(name, DAY),
        lambda s, task, name: s[2].create(name, 1, "T", 1),
        lambda s, task, name: s[2].update(name, task, "T"),
        lambda s, task, name: s[2].delete(name, task),
        lambda s, task, name: s[2].change_status(name, task, "COMPLETED"),
        lambda s, task, name: s[2].list_for(name),
    ],
)
def test_every_service_operation_requires_a_name(
    services: Services,
    session_factory: sessionmaker[Session],
    task_id: int,
    call: Callable[[Services, int, str | None], Any],
    name: str | None,
) -> None:
    before = row_counts(session_factory)

    with pytest.raises(DomainError) as caught:
        call(services, task_id, name)

    assert caught.value.code == "NAME_REQUIRED"
    assert row_counts(session_factory) == before


@pytest.mark.parametrize(
    ("call", "field"),
    [
        (lambda s, task: s[1].create("Sheba", None, DAY, []), "title"),
        (lambda s, task: s[1].create("Sheba", " ", DAY, []), "title"),
        (lambda s, task: s[1].create("Sheba", "T", None, []), "date"),
        (lambda s, task: s[2].change_status("Rahul", task, "DONE"), "status"),
    ],
)
def test_services_validate_titles_dates_and_statuses(
    services: Services,
    session_factory: sessionmaker[Session],
    task_id: int,
    call: Call,
    field: str,
) -> None:
    before = row_counts(session_factory)

    with pytest.raises(DomainError) as caught:
        call(services, task_id)

    assert caught.value.details[0].field == field
    assert row_counts(session_factory) == before
