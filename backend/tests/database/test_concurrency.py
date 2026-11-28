"""A permission check must not be invalidated by a writer that commits during the request."""

import threading
from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.core.errors import ForbiddenError
from app.core.unit_of_work import UnitOfWork
from app.repositories.meeting_repository import MeetingRepository
from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService
from tests.helpers import create_meeting, insert_task, person_id


def task_service(session: Session) -> TaskService:
    return TaskService(TaskRepository(session), MeetingRepository(session), UnitOfWork(session))


def test_former_assignee_cannot_slip_past_a_reassignment(
    client: TestClient, session_factory: sessionmaker[Session]
) -> None:
    meeting = create_meeting(client)
    task_id = insert_task(session_factory, meeting["id"], person_id(meeting, "Rahul"))
    outcome: list[Any] = []

    def former_assignee_changes_status() -> None:
        with session_factory() as session:
            try:
                outcome.append(task_service(session).change_status("Rahul", task_id, "COMPLETED"))
            except Exception as error:
                outcome.append(error)

    competitor = threading.Thread(target=former_assignee_changes_status)

    with session_factory() as session, UnitOfWork(session).write():
        task = TaskRepository(session).get_with_context(task_id)
        assert task is not None
        task.assignee_id = person_id(meeting, "John")
        session.flush()
        # The reassignment is made but not yet committed when the status change arrives.
        competitor.start()
        competitor.join(timeout=0.5)
        assert competitor.is_alive(), "the status change must wait for the other writer"

    competitor.join(timeout=10)
    assert len(outcome) == 1
    assert isinstance(outcome[0], ForbiddenError), outcome[0]
    with session_factory() as session:
        saved = TaskRepository(session).get_with_context(task_id)
        assert saved is not None
        assert (saved.assignee.name, saved.status) == ("John", "TODO")
