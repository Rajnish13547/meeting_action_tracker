from dataclasses import dataclass

from app.domain.status import TaskStatus
from app.models.person import Person


@dataclass(frozen=True)
class Task:
    id: int
    meeting_id: int
    title: str
    assignee: Person
    status: TaskStatus
