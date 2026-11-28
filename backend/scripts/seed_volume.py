"""Fill a database with test data through the application services (quickstart.md scenario 8).

    uv run python -m scripts.seed_volume --meetings 500 --tasks 2000

The database is the one named by MAT_DATABASE_URL and must already be migrated.
"""

import argparse
import random
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import date, timedelta

from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.core.database import create_db_engine, create_session_factory
from app.core.unit_of_work import UnitOfWork
from app.repositories.meeting_repository import MeetingRepository
from app.repositories.person_repository import PersonRepository
from app.repositories.task_repository import TaskRepository
from app.services.meeting_service import MeetingService
from app.services.task_service import TaskService

PEOPLE = 50
DAYS_AROUND_TODAY = 180
ATTENDEES_PER_MEETING = 5


def person_name(number: int) -> str:
    return f"Load Person {number:02d}"


# Each use case gets its own session, as each request does.
@contextmanager
def meeting_service(factory: sessionmaker[Session]) -> Iterator[MeetingService]:
    with factory() as session:
        yield MeetingService(
            MeetingRepository(session), PersonRepository(session), UnitOfWork(session)
        )


@contextmanager
def task_service(factory: sessionmaker[Session]) -> Iterator[TaskService]:
    with factory() as session:
        yield TaskService(TaskRepository(session), MeetingRepository(session), UnitOfWork(session))


def seed(factory: sessionmaker[Session], meeting_count: int, task_count: int) -> None:
    choose = random.Random(2026)
    names = [person_name(number) for number in range(1, PEOPLE + 1)]
    created: list[tuple[str, int, list[int]]] = []

    for number in range(meeting_count):
        attendees = choose.sample(names, ATTENDEES_PER_MEETING)
        offset = choose.randint(-DAYS_AROUND_TODAY, DAYS_AROUND_TODAY)
        with meeting_service(factory) as meetings:
            meeting = meetings.create(
                attendees[0],
                f"Volume meeting {number + 1}",
                date.today() + timedelta(days=offset),
                attendees,
            )
        created.append((attendees[0], meeting.id, [person.id for person in meeting.attendees]))

    for number in range(task_count):
        creator, meeting_id, attendee_ids = created[number % len(created)]
        with task_service(factory) as tasks:
            tasks.create(
                creator, meeting_id, f"Volume task {number + 1}", choose.choice(attendee_ids)
            )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--meetings", type=int, default=500)
    parser.add_argument("--tasks", type=int, default=2000)
    parser.add_argument(
        "--force", action="store_true", help="add data even if the database already has meetings"
    )
    options = parser.parse_args()
    if options.meetings < 1 or options.tasks < 0:
        parser.error("--meetings must be at least 1 and --tasks must not be negative")

    url = Settings().database_url
    engine = create_db_engine(url)
    factory = create_session_factory(engine)
    try:
        with meeting_service(factory) as meetings:
            existing = meetings.list_between(person_name(1), date.min, date.max)
        if existing and not options.force:
            parser.error(f"{url} already has meetings. Use a separate database, or pass --force.")
        print(f"Adding {options.meetings} meetings and {options.tasks} tasks to {url}")
        seed(factory, options.meetings, options.tasks)
        print("Done.")
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
