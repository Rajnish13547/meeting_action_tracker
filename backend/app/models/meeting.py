from dataclasses import dataclass
from datetime import date

from app.models.person import Person


@dataclass(frozen=True)
class Meeting:
    id: int
    title: str
    meeting_date: date
    creator: Person
    attendees: tuple[Person, ...]
    """In the order they were listed, without repeats."""
