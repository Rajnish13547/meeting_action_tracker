from datetime import date as Date

from pydantic import Field

from app.schemas.common import IsoDate, Person, RequestModel, ResponseModel
from app.schemas.task import Task


class MeetingCreate(RequestModel):
    title: str = Field(description="1 to 120 characters after trimming")
    date: IsoDate
    attendees: list[str] = Field(
        default_factory=list,
        description=(
            "Names. Blanks and duplicates are ignored. If none remain, the creator is the only "
            "attendee."
        ),
    )


class MeetingSummary(ResponseModel):
    id: int
    title: str
    date: Date
    created_by: Person
    task_count: int


class MeetingList(ResponseModel):
    items: list[MeetingSummary]


class MeetingDetail(ResponseModel):
    id: int
    title: str
    date: Date
    created_by: Person
    attendees: list[Person]
    tasks: list[Task]
    task_count: int
    can_manage_tasks: bool
