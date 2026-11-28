"""Database entities. Importing this package registers every table on ``Base.metadata``."""

from app.models.attendance import Attendance
from app.models.base import Base
from app.models.meeting import Meeting
from app.models.person import Person
from app.models.task import Task

__all__ = ["Attendance", "Base", "Meeting", "Person", "Task"]
