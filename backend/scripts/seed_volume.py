"""Fill a running backend with test data through its API (quickstart.md scenario 8).

    uv run python -m scripts.seed_volume --meetings 500 --tasks 2000

Data lives in the backend's memory: restart the backend to clear it.
"""

import argparse
import os
import random
from datetime import date, timedelta
from urllib.parse import quote

import httpx2

PEOPLE = 50
DAYS_AROUND_TODAY = 180
ATTENDEES_PER_MEETING = 5


def person_name(number: int) -> str:
    return f"Load Person {number:02d}"


def as_person(name: str) -> dict[str, str]:
    return {"X-Person-Name": quote(name, safe="")}


def seed(client: httpx2.Client, meeting_count: int, task_count: int) -> None:
    """``client`` must have the API's ``/api`` address as its base."""
    choose = random.Random(2026)
    names = [person_name(number) for number in range(1, PEOPLE + 1)]
    created: list[tuple[str, int, list[int]]] = []

    for number in range(meeting_count):
        attendees = choose.sample(names, ATTENDEES_PER_MEETING)
        offset = choose.randint(-DAYS_AROUND_TODAY, DAYS_AROUND_TODAY)
        response = client.post(
            "meetings",
            headers=as_person(attendees[0]),
            json={
                "title": f"Volume meeting {number + 1}",
                "date": (date.today() + timedelta(days=offset)).isoformat(),
                "attendees": attendees,
            },
        )
        response.raise_for_status()
        meeting = response.json()
        created.append((attendees[0], meeting["id"], [p["id"] for p in meeting["attendees"]]))

    for number in range(task_count):
        creator, meeting_id, attendee_ids = created[number % len(created)]
        client.post(
            f"meetings/{meeting_id}/tasks",
            headers=as_person(creator),
            json={"title": f"Volume task {number + 1}", "assigneeId": choose.choice(attendee_ids)},
        ).raise_for_status()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--base-url", default=os.environ.get("MAT_PROXY_TARGET", "http://127.0.0.1:8000")
    )
    parser.add_argument("--meetings", type=int, default=500)
    parser.add_argument("--tasks", type=int, default=2000)
    parser.add_argument(
        "--force", action="store_true", help="add data even if the backend already has meetings"
    )
    options = parser.parse_args()
    if options.meetings < 1 or options.tasks < 0:
        parser.error("--meetings must be at least 1 and --tasks must not be negative")

    with httpx2.Client(base_url=f"{options.base_url.rstrip('/')}/api/", timeout=30) as client:
        existing = client.get(
            "meetings",
            headers=as_person(person_name(1)),
            params={"from": date.min.isoformat(), "to": date.max.isoformat()},
        )
        existing.raise_for_status()
        if existing.json()["items"] and not options.force:
            parser.error(f"{options.base_url} already has meetings. Restart it, or pass --force.")
        print(f"Adding {options.meetings} meetings and {options.tasks} tasks")
        seed(client, options.meetings, options.tasks)
        print("Done.")


if __name__ == "__main__":
    main()
