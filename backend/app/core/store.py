"""All shared data, held in memory by the one backend process (research.md section 4)."""

import threading
from dataclasses import dataclass, field

from app.models import Meeting, Person, Task


@dataclass
class Tables:
    """The records, keyed by ID. Entities are immutable, so a shallow copy is a snapshot."""

    people: dict[int, Person] = field(default_factory=dict)
    person_ids_by_key: dict[str, int] = field(default_factory=dict)
    meetings: dict[int, Meeting] = field(default_factory=dict)
    tasks: dict[int, Task] = field(default_factory=dict)
    # The last ID given out per kind. IDs only increase, so none is ever reused.
    last_person_id: int = 0
    last_meeting_id: int = 0
    last_task_id: int = 0

    def copy(self) -> "Tables":
        return Tables(
            people=dict(self.people),
            person_ids_by_key=dict(self.person_ids_by_key),
            meetings=dict(self.meetings),
            tasks=dict(self.tasks),
            last_person_id=self.last_person_id,
            last_meeting_id=self.last_meeting_id,
            last_task_id=self.last_task_id,
        )


class Store:
    """One per application. Hold ``lock`` while reading or changing ``tables``."""

    def __init__(self) -> None:
        self.tables = Tables()
        self.lock = threading.RLock()
