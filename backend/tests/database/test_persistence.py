from fastapi.testclient import TestClient

from app.core.config import Settings
from app.main import create_app
from tests.conftest import as_person
from tests.helpers import create_meeting


def test_data_survives_a_restart(database_url: str) -> None:
    with TestClient(create_app(Settings(database_url=database_url))) as first_run:
        meeting = create_meeting(first_run)

    with TestClient(create_app(Settings(database_url=database_url))) as second_run:
        reloaded = second_run.get(f"/api/meetings/{meeting['id']}", headers=as_person("Sheba"))
        known = second_run.post("/api/people", json={"name": "rahul"})

    assert reloaded.json() == meeting
    assert known.status_code == 200
    assert known.json()["name"] == "Rahul"
