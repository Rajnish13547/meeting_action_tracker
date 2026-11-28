from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    Text,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.status import TaskStatus
from app.domain.text import TASK_TITLE_MAX_LENGTH
from app.models.base import Base

if TYPE_CHECKING:
    from app.models.meeting import Meeting
    from app.models.person import Person

_STATUS_VALUES = ", ".join(f"'{status.value}'" for status in TaskStatus)


class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = (
        CheckConstraint(
            f"length(title) BETWEEN 1 AND {TASK_TITLE_MAX_LENGTH}", name="title_length"
        ),
        CheckConstraint(f"status IN ({_STATUS_VALUES})", name="status_value"),
        # BR-09: the assignee must be an attendee of the same meeting.
        ForeignKeyConstraint(
            ["meeting_id", "assignee_id"],
            ["meeting_attendees.meeting_id", "meeting_attendees.person_id"],
            name="fk_tasks_assignee_attends_meeting",
        ),
        Index("ix_tasks_meeting_id_assignee_id", "meeting_id", "assignee_id"),
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    meeting_id: Mapped[int] = mapped_column(
        ForeignKey("meetings.id", ondelete="CASCADE"), nullable=False
    )
    assignee_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(
        Text, nullable=False, server_default=text(f"'{TaskStatus.TODO.value}'")
    )

    meeting: Mapped[Meeting] = relationship(back_populates="tasks", lazy="raise")
    assignee: Mapped[Person] = relationship(
        primaryjoin="foreign(Task.assignee_id) == Person.id", viewonly=True, lazy="raise"
    )
