from collections.abc import Iterator

import pytest
from alembic.autogenerate import compare_metadata
from alembic.runtime.migration import MigrationContext
from sqlalchemy import Connection, text
from sqlalchemy.exc import IntegrityError

from app.core.database import create_db_engine
from app.models import Base


@pytest.fixture
def connection(database_url: str) -> Iterator[Connection]:
    engine = create_db_engine(database_url)
    with engine.connect() as db:
        db.execute(text("INSERT INTO people (id, name, name_key) VALUES (1,'A','a'), (2,'B','b')"))
        db.execute(
            text(
                "INSERT INTO meetings (id, title, meeting_date, creator_id) "
                "VALUES (1, 'M', '2026-09-10', 1)"
            )
        )
        db.execute(
            text("INSERT INTO meeting_attendees (meeting_id, person_id, position) VALUES (1,1,0)")
        )
        yield db
    engine.dispose()


def test_migrations_match_the_models(connection: Connection) -> None:
    differences = compare_metadata(MigrationContext.configure(connection), Base.metadata)
    assert differences == []


def test_connection_pragmas(connection: Connection) -> None:
    assert connection.execute(text("PRAGMA foreign_keys")).scalar() == 1
    assert connection.execute(text("PRAGMA journal_mode")).scalar() == "wal"
    assert connection.execute(text("PRAGMA busy_timeout")).scalar() == 5000


@pytest.mark.parametrize(
    "statement",
    [
        "INSERT INTO people (name, name_key) VALUES ('', 'empty')",
        f"INSERT INTO people (name, name_key) VALUES ('{'x' * 51}', 'long')",
        "INSERT INTO people (name, name_key) VALUES ('Other', 'a')",
        "INSERT INTO people (name) VALUES ('NoKey')",
        "INSERT INTO meetings (title, meeting_date, creator_id) VALUES ('', '2026-01-01', 1)",
        f"INSERT INTO meetings (title, meeting_date, creator_id) VALUES ('{'x' * 121}', "
        "'2026-01-01', 1)",
        "INSERT INTO meetings (title, creator_id) VALUES ('No date', 1)",
        "INSERT INTO meetings (title, meeting_date, creator_id) VALUES ('T', '2026-01-01', 99)",
        "INSERT INTO meeting_attendees (meeting_id, person_id, position) VALUES (1, 1, 1)",
        "INSERT INTO meeting_attendees (meeting_id, person_id, position) VALUES (99, 1, 0)",
        "INSERT INTO meeting_attendees (meeting_id, person_id, position) VALUES (1, 99, 0)",
        "INSERT INTO tasks (meeting_id, assignee_id, title) VALUES (1, 1, '')",
        f"INSERT INTO tasks (meeting_id, assignee_id, title) VALUES (1, 1, '{'x' * 201}')",
        "INSERT INTO tasks (meeting_id, assignee_id, title, status) VALUES (1, 1, 'T', 'DONE')",
        "INSERT INTO tasks (meeting_id, title) VALUES (1, 'No assignee')",
        "INSERT INTO tasks (assignee_id, title) VALUES (1, 'No meeting')",
        # BR-09: person 2 exists but does not attend meeting 1.
        "INSERT INTO tasks (meeting_id, assignee_id, title) VALUES (1, 2, 'Not attending')",
        "DELETE FROM people WHERE id = 1",
    ],
)
def test_constraints_reject_bad_rows(connection: Connection, statement: str) -> None:
    with pytest.raises(IntegrityError):
        connection.execute(text(statement))


def test_new_task_defaults_to_todo(connection: Connection) -> None:
    connection.execute(text("INSERT INTO tasks (meeting_id, assignee_id, title) VALUES (1,1,'T')"))
    assert connection.execute(text("SELECT status FROM tasks")).scalar() == "TODO"


@pytest.mark.parametrize(
    ("table", "insert"),
    [
        ("tasks", "INSERT INTO tasks (meeting_id, assignee_id, title) VALUES (1, 1, 'T')"),
        (
            "meetings",
            "INSERT INTO meetings (title, meeting_date, creator_id) VALUES ('N', '2026-01-01', 1)",
        ),
        ("people", "INSERT INTO people (name, name_key) VALUES ('C', 'c')"),
    ],
)
def test_deleted_ids_are_never_reused(connection: Connection, table: str, insert: str) -> None:
    first = connection.execute(text(insert)).lastrowid
    connection.execute(text(f"DELETE FROM {table} WHERE id = :id"), {"id": first})
    if table == "people":
        insert = "INSERT INTO people (name, name_key) VALUES ('D', 'd')"
    assert connection.execute(text(insert)).lastrowid > first
