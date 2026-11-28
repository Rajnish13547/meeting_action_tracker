"""The end-to-end example, through the API only (constitution principle XII)."""

from typing import Any

from fastapi.testclient import TestClient

from tests.conftest import as_person


def test_sheba_and_rahul_walkthrough(client: TestClient) -> None:
    # Sheba enters their name and creates the meeting.
    assert client.post("/api/people", json={"name": "Sheba"}).status_code == 201
    meeting = client.post(
        "/api/meetings",
        json={
            "title": "Project Discussion",
            "date": "2026-09-10",
            "attendees": ["Sheba", "Rahul", "John"],
        },
        headers=as_person("Sheba"),
    ).json()
    ids = {person["name"]: person["id"] for person in meeting["attendees"]}

    # Sheba adds three tasks and assigns them.
    for title, assignee in [
        ("Prepare presentation", "Rahul"),
        ("Design document", "Sheba"),
        ("Review presentation", "John"),
    ]:
        response = client.post(
            f"/api/meetings/{meeting['id']}/tasks",
            json={"title": title, "assigneeId": ids[assignee]},
            headers=as_person("Sheba"),
        )
        assert response.status_code == 201

    # Rahul enters their name later and finds the meeting on the calendar.
    assert client.post("/api/people", json={"name": "rahul"}).json()["name"] == "Rahul"
    calendar: list[dict[str, Any]] = client.get(
        "/api/meetings?from=2026-09-01&to=2026-09-30", headers=as_person("Rahul")
    ).json()["items"]
    assert [(item["title"], item["taskCount"]) for item in calendar] == [("Project Discussion", 3)]

    # Rahul sees only their own task, starts it, and completes it.
    mine = client.get("/api/my-tasks", headers=as_person("Rahul")).json()["items"]
    assert [(task["title"], task["status"]) for task in mine] == [("Prepare presentation", "TODO")]
    for status in ["IN_PROGRESS", "COMPLETED"]:
        response = client.put(
            f"/api/tasks/{mine[0]['id']}/status",
            json={"status": status},
            headers=as_person("Rahul"),
        )
        assert response.json()["status"] == status

    # Sheba opens the meeting and sees the completed task.
    seen = client.get(f"/api/meetings/{meeting['id']}", headers=as_person("Sheba")).json()
    assert {task["title"]: task["status"] for task in seen["tasks"]} == {
        "Prepare presentation": "COMPLETED",
        "Design document": "TODO",
        "Review presentation": "TODO",
    }
