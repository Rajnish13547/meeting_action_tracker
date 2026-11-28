"""Maps service results to response models."""

from collections.abc import Sequence

from app.schemas.common import Person
from app.schemas.meeting import MeetingDetail, MeetingList, MeetingSummary
from app.schemas.task import MyTask, MyTaskList, Task
from app.services.results import (
    MeetingSummaryView,
    MeetingView,
    MyTaskView,
    PersonView,
    TaskView,
)


def person(view: PersonView) -> Person:
    return Person(id=view.id, name=view.name)


def task(view: TaskView) -> Task:
    return Task(
        id=view.id,
        meeting_id=view.meeting_id,
        title=view.title,
        assignee=person(view.assignee),
        status=view.status,
        can_change_status=view.can_change_status,
    )


def my_task_list(views: Sequence[MyTaskView]) -> MyTaskList:
    return MyTaskList(
        items=[
            MyTask(
                **task(view.task).model_dump(),
                meeting_title=view.meeting_title,
                meeting_date=view.meeting_date,
            )
            for view in views
        ]
    )


def meeting_list(views: Sequence[MeetingSummaryView]) -> MeetingList:
    return MeetingList(
        items=[
            MeetingSummary(
                id=view.id,
                title=view.title,
                date=view.date,
                created_by=person(view.created_by),
                task_count=view.task_count,
            )
            for view in views
        ]
    )


def meeting_detail(view: MeetingView) -> MeetingDetail:
    return MeetingDetail(
        id=view.id,
        title=view.title,
        date=view.date,
        created_by=person(view.created_by),
        attendees=[person(attendee) for attendee in view.attendees],
        tasks=[task(item) for item in view.tasks],
        task_count=view.task_count,
        can_manage_tasks=view.can_manage_tasks,
    )
