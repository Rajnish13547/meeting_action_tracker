"""Stored entities. They are immutable: a change replaces the stored object."""

from app.models.meeting import Meeting
from app.models.person import Person
from app.models.task import Task

__all__ = ["Meeting", "Person", "Task"]
