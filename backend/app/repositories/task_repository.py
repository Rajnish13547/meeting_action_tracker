from sqlalchemy import select
from sqlalchemy.orm import Session, contains_eager, joinedload

from app.models import Meeting, Person, Task


class TaskRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, task: Task) -> None:
        self._session.add(task)
        self._session.flush()

    def get_with_context(self, task_id: int) -> Task | None:
        """The task with its assignee and its meeting's creator and attendances."""
        meeting = joinedload(Task.meeting)
        statement = (
            select(Task)
            .where(Task.id == task_id)
            .options(
                joinedload(Task.assignee),
                meeting.joinedload(Meeting.creator),
                meeting.selectinload(Meeting.attendances),
            )
            .execution_options(populate_existing=True)
        )
        return self._session.scalars(statement).one_or_none()

    def delete(self, task: Task) -> None:
        self._session.delete(task)
        self._session.flush()

    def list_for_assignee(self, name_key: str) -> list[Task]:
        """A person's tasks across all meetings, with each task's meeting and assignee."""
        statement = (
            select(Task)
            .join(Task.assignee)
            .join(Task.meeting)
            .options(contains_eager(Task.assignee), contains_eager(Task.meeting))
            .where(Person.name_key == name_key)
            .order_by(Meeting.meeting_date, Task.id)
        )
        return list(self._session.scalars(statement))
