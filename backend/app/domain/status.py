"""The three task statuses (BR-10)."""

from enum import StrEnum

from app.core.errors import invalid_field


class TaskStatus(StrEnum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"


def parse_status(value: str) -> TaskStatus:
    try:
        return TaskStatus(value)
    except ValueError:
        raise invalid_field("status", "Choose To Do, In Progress, or Completed.") from None
