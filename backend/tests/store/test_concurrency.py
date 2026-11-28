"""A permission check must not be invalidated by a writer that acts during the request."""

import threading
from dataclasses import replace
from typing import Any

from fastapi.testclient import TestClient

from app.core.errors import ForbiddenError
from app.core.store import Store
from app.core.unit_of_work import UnitOfWork
from app.repositories.meeting_repository import MeetingRepository
from app.repositories.task_repository import TaskRepository
from app.services.task_service import TaskService
from tests.helpers import create_meeting, insert_task, person_id


def test_former_assignee_cannot_slip_past_a_reassignment(client: TestClient, store: Store) -> None:
    meeting = create_meeting(client)
    task_id = insert_task(store, meeting["id"], person_id(meeting, "Rahul"))
    tasks = TaskRepository(store)
    service = TaskService(tasks, MeetingRepository(store), UnitOfWork(store))
    outcome: list[Any] = []

    def former_assignee_changes_status() -> None:
        try:
            outcome.append(service.change_status("Rahul", task_id, "COMPLETED"))
        except Exception as error:
            outcome.append(error)

    competitor = threading.Thread(target=former_assignee_changes_status)

    with UnitOfWork(store).write():
        task = tasks.get(task_id)
        assert task is not None
        john = store.tables.people[person_id(meeting, "John")]
        # The reassignment is under way when the status change arrives.
        competitor.start()
        competitor.join(timeout=0.5)
        assert competitor.is_alive(), "the status change must wait for the other writer"
        tasks.save(replace(task, assignee=john))

    competitor.join(timeout=10)
    assert len(outcome) == 1
    assert isinstance(outcome[0], ForbiddenError), outcome[0]
    saved = tasks.get(task_id)
    assert saved is not None
    assert (saved.assignee.name, saved.status) == ("John", "TODO")
