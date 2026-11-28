from collections import Counter
from collections.abc import Iterable, Sequence
from datetime import date

from app.core.store import Store
from app.models import Meeting, Person


class MeetingRepository:
    def __init__(self, store: Store) -> None:
        self._store = store

    def add(
        self, title: str, meeting_date: date, creator: Person, attendees: Sequence[Person]
    ) -> Meeting:
        tables = self._store.tables
        tables.last_meeting_id += 1
        meeting = Meeting(
            id=tables.last_meeting_id,
            title=title,
            meeting_date=meeting_date,
            creator=creator,
            attendees=tuple(attendees),
        )
        tables.meetings[meeting.id] = meeting
        return meeting

    def get(self, meeting_id: int) -> Meeting | None:
        return self._store.tables.meetings.get(meeting_id)

    def list_between(self, first: date, last: date) -> list[tuple[Meeting, int]]:
        """Meetings in the inclusive range with their task counts, oldest first."""
        found = (
            meeting
            for meeting in self._store.tables.meetings.values()
            if first <= meeting.meeting_date <= last
        )
        return self._with_task_counts(sorted(found, key=_date_then_id))

    def list_previous(self, name_key: str, before: date) -> list[tuple[Meeting, int]]:
        """Meetings dated before ``before`` that the person created or attends, newest first."""
        found = (
            meeting
            for meeting in self._store.tables.meetings.values()
            if meeting.meeting_date < before
            and any(person.name_key == name_key for person in (meeting.creator, *meeting.attendees))
        )
        return self._with_task_counts(sorted(found, key=_date_then_id, reverse=True))

    def _with_task_counts(self, meetings: Iterable[Meeting]) -> list[tuple[Meeting, int]]:
        counts = Counter(task.meeting_id for task in self._store.tables.tasks.values())
        return [(meeting, counts[meeting.id]) for meeting in meetings]


def _date_then_id(meeting: Meeting) -> tuple[date, int]:
    return meeting.meeting_date, meeting.id
