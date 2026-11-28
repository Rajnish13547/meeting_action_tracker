from datetime import date

from sqlalchemy import ColumnElement, Select, func, or_, select
from sqlalchemy.orm import Session, aliased, contains_eager, joinedload, selectinload

from app.models import Attendance, Meeting, Person, Task


class MeetingRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, meeting: Meeting) -> None:
        """Save a new meeting together with its attendances."""
        self._session.add(meeting)
        self._session.flush()

    def get_with_details(self, meeting_id: int) -> Meeting | None:
        """The meeting with its creator, attendees, tasks, and assignees."""
        statement = (
            select(Meeting)
            .where(Meeting.id == meeting_id)
            .options(
                joinedload(Meeting.creator),
                selectinload(Meeting.attendances).joinedload(Attendance.person),
                selectinload(Meeting.tasks).joinedload(Task.assignee),
            )
            .execution_options(populate_existing=True)
        )
        return self._session.scalars(statement).one_or_none()

    def list_between(self, first: date, last: date) -> list[tuple[Meeting, int]]:
        """Meetings in the inclusive range with their creators and task counts."""
        statement = self._summaries(Meeting.meeting_date.between(first, last)).order_by(
            Meeting.meeting_date, Meeting.id
        )
        return self._rows(statement)

    def list_previous(self, name_key: str, before: date) -> list[tuple[Meeting, int]]:
        """Meetings dated before ``before`` that the person created or attends, newest first."""
        attendee = aliased(Person)
        attended = (
            select(Attendance.meeting_id)
            .join(attendee, Attendance.person_id == attendee.id)
            .where(attendee.name_key == name_key)
        )
        statement = self._summaries(
            Meeting.meeting_date < before,
            or_(Person.name_key == name_key, Meeting.id.in_(attended)),
        ).order_by(Meeting.meeting_date.desc(), Meeting.id.desc())
        return self._rows(statement)

    @staticmethod
    def _summaries(*conditions: ColumnElement[bool]) -> Select[Meeting, int]:
        """One row per matching meeting: the meeting, its creator, and its task count."""
        return (
            select(Meeting, func.count(Task.id))
            .join(Meeting.creator)
            .outerjoin(Task, Task.meeting_id == Meeting.id)
            .options(contains_eager(Meeting.creator))
            .where(*conditions)
            .group_by(Meeting.id)
        )

    def _rows(self, statement: Select[Meeting, int]) -> list[tuple[Meeting, int]]:
        return [(meeting, count) for meeting, count in self._session.execute(statement)]
