"""Meeting use cases. BR-02 to BR-06."""

from collections.abc import Sequence
from datetime import date

from app.core.errors import FieldProblem, InvalidInputError, NotFoundError
from app.core.unit_of_work import UnitOfWork
from app.domain.names import Actor, parse_name, tidy_name
from app.domain.text import MEETING_TITLE_MAX_LENGTH, parse_title, require_date
from app.models import Attendance, Meeting
from app.repositories.meeting_repository import MeetingRepository
from app.repositories.person_repository import PersonRepository
from app.services.actor import resolve_actor
from app.services.person_service import ensure_person
from app.services.results import MeetingSummaryView, MeetingView, meeting_summary, meeting_view


def meeting_not_found() -> NotFoundError:
    return NotFoundError("MEETING_NOT_FOUND", "This meeting does not exist.")


def _parse_attendees(names: Sequence[str]) -> list[Actor]:
    """Ignore blanks and keep the first of any duplicates."""
    unique: dict[str, Actor] = {}
    for raw in names:
        if not tidy_name(raw):
            continue
        parsed = parse_name(raw, field="attendees")
        unique.setdefault(parsed.key, parsed)
    return list(unique.values())


class MeetingService:
    def __init__(
        self,
        meetings: MeetingRepository,
        people: PersonRepository,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._meetings = meetings
        self._people = people
        self._unit_of_work = unit_of_work

    def create(
        self,
        acting_name: str | None,
        title: str | None,
        meeting_date: date | None,
        attendee_names: Sequence[str],
    ) -> MeetingView:
        actor = resolve_actor(acting_name)
        clean_title = parse_title(title, MEETING_TITLE_MAX_LENGTH)
        clean_date = require_date(meeting_date)
        listed = _parse_attendees(attendee_names)

        with self._unit_of_work.write():
            creator, _ = ensure_person(self._people, actor)
            # A meeting always has an attendee: the creator, if nobody else is listed.
            attendees = [ensure_person(self._people, name)[0] for name in listed] or [creator]
            meeting = Meeting(
                title=clean_title,
                meeting_date=clean_date,
                creator=creator,
                attendances=[
                    Attendance(person=person, position=position)
                    for position, person in enumerate(attendees)
                ],
            )
            self._meetings.add(meeting)
            return self._view(meeting.id, actor)

    def get(self, acting_name: str | None, meeting_id: int) -> MeetingView:
        """BR-05: anyone with a name can open any meeting."""
        return self._view(meeting_id, resolve_actor(acting_name))

    def list_between(
        self, acting_name: str | None, first: date, last: date
    ) -> list[MeetingSummaryView]:
        """BR-05: the calendar shows every meeting, whoever is asking."""
        resolve_actor(acting_name)
        if last < first:
            message = "The end date must not be earlier than the start date."
            raise InvalidInputError("INVALID_DATE_RANGE", message, [FieldProblem("to", message)])
        return [meeting_summary(*row) for row in self._meetings.list_between(first, last)]

    def list_previous(self, acting_name: str | None, before: date) -> list[MeetingSummaryView]:
        """BR-06: past meetings stay available to their attendees (and their creator)."""
        actor = resolve_actor(acting_name)
        rows = self._meetings.list_previous(actor.key, before)
        return [meeting_summary(*row) for row in rows]

    def _view(self, meeting_id: int, actor: Actor) -> MeetingView:
        meeting = self._meetings.get_with_details(meeting_id)
        if meeting is None:
            raise meeting_not_found()
        return meeting_view(meeting, actor)
