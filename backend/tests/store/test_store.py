"""The in-memory store: atomic writes, IDs, and lifetime (constitution principle IV)."""

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.store import Store
from app.core.unit_of_work import UnitOfWork
from app.main import create_app
from app.repositories.person_repository import PersonRepository
from tests.conftest import as_person
from tests.helpers import create_meeting, insert_task, person_id, row_counts


def test_a_failed_write_changes_nothing(store: Store) -> None:
    people, unit = PersonRepository(store), UnitOfWork(store)
    with unit.write():
        people.add("Sheba", "sheba")

    with pytest.raises(RuntimeError), unit.write():
        people.add("Rahul", "rahul")
        raise RuntimeError("failure part way through")

    assert row_counts(store) == (1, 0, 0, 0)
    assert people.get_by_key("rahul") is None


def test_deleted_task_ids_are_not_reused(client: TestClient, store: Store) -> None:
    meeting = create_meeting(client)
    rahul = person_id(meeting, "Rahul")
    first = insert_task(store, meeting["id"], rahul)
    assert client.delete(f"/api/tasks/{first}", headers=as_person("Sheba")).status_code == 204

    assert insert_task(store, meeting["id"], rahul) > first


def test_every_request_shares_one_store_and_a_restart_empties_it() -> None:
    with TestClient(create_app(Settings(cors_origins=""))) as first_run:
        meeting = create_meeting(first_run)
        seen = first_run.get(f"/api/meetings/{meeting['id']}", headers=as_person("Rahul"))
        assert seen.status_code == 200

    with TestClient(create_app(Settings(cors_origins=""))) as second_run:
        gone = second_run.get(f"/api/meetings/{meeting['id']}", headers=as_person("Sheba"))

    assert gone.status_code == 404
