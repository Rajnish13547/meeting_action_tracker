from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.text import MEETING_TITLE_MAX_LENGTH
from app.models.base import Base

if TYPE_CHECKING:
    from app.models.attendance import Attendance
    from app.models.person import Person
    from app.models.task import Task


class Meeting(Base):
    __tablename__ = "meetings"
    __table_args__ = (
        CheckConstraint(
            f"length(title) BETWEEN 1 AND {MEETING_TITLE_MAX_LENGTH}", name="title_length"
        ),
        {"sqlite_autoincrement": True},
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    meeting_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    creator_id: Mapped[int] = mapped_column(
        ForeignKey("people.id", ondelete="RESTRICT"), nullable=False, index=True
    )

    # lazy="raise": only repositories load related rows, never an accidental attribute access.
    creator: Mapped[Person] = relationship(lazy="raise")
    attendances: Mapped[list[Attendance]] = relationship(
        back_populates="meeting",
        order_by="Attendance.position",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="raise",
    )
    tasks: Mapped[list[Task]] = relationship(
        back_populates="meeting", order_by="Task.id", passive_deletes=True, lazy="raise"
    )
