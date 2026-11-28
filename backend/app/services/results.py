"""What services return. Entities stay inside the service and repository layers."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date

from app.domain.names import Actor
from app.domain.status import TaskStatus
from app.models import Meeting, Person, Task


@dataclass(frozen=True)
class PersonView:
    id: int
    name: str


@dataclass(frozen=True)
class TaskView:
    id: int
    meeting_id: int
    title: str
    assignee: PersonView
    status: TaskStatus
    can_change_status: bool


@dataclass(frozen=True)
class MyTaskView:
    task: TaskView
    meeting_title: str
    meeting_date: date


@dataclass(frozen=True)
class MeetingSummaryView:
    id: int
    title: str
    date: date
    created_by: PersonView
    task_count: int


@dataclass(frozen=True)
class MeetingView:
    id: int
    title: str
    date: date
    created_by: PersonView
    attendees: tuple[PersonView, ...]
    tasks: tuple[TaskView, ...]
    can_manage_tasks: bool

    @property
    def task_count(self) -> int:
        return len(self.tasks)


def person_view(person: Person) -> PersonView:
    return PersonView(id=person.id, name=person.name)


def task_view(task: Task, actor: Actor) -> TaskView:
    return TaskView(
        id=task.id,
        meeting_id=task.meeting_id,
        title=task.title,
        assignee=person_view(task.assignee),
        status=task.status,
        can_change_status=task.assignee.name_key == actor.key,
    )


def my_task_view(task: Task, meeting: Meeting, actor: Actor) -> MyTaskView:
    return MyTaskView(
        task=task_view(task, actor),
        meeting_title=meeting.title,
        meeting_date=meeting.meeting_date,
    )


def meeting_summary(meeting: Meeting, task_count: int) -> MeetingSummaryView:
    return MeetingSummaryView(
        id=meeting.id,
        title=meeting.title,
        date=meeting.meeting_date,
        created_by=person_view(meeting.creator),
        task_count=task_count,
    )


def meeting_view(meeting: Meeting, tasks: Sequence[Task], actor: Actor) -> MeetingView:
    return MeetingView(
        id=meeting.id,
        title=meeting.title,
        date=meeting.meeting_date,
        created_by=person_view(meeting.creator),
        attendees=tuple(person_view(person) for person in meeting.attendees),
        tasks=tuple(task_view(task, actor) for task in tasks),
        can_manage_tasks=meeting.creator.name_key == actor.key,
    )
