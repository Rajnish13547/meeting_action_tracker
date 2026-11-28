"""Task use cases. BR-07 to BR-13.

Every write runs in one write transaction, and checks run in this order: the record exists,
the person is allowed, the input is valid for that record.
"""

from app.core.errors import ForbiddenError, NotFoundError, invalid_field
from app.core.unit_of_work import UnitOfWork
from app.domain.names import Actor
from app.domain.status import TaskStatus, parse_status
from app.domain.text import TASK_TITLE_MAX_LENGTH, parse_title
from app.models import Meeting, Task
from app.repositories.meeting_repository import MeetingRepository
from app.repositories.task_repository import TaskRepository
from app.services.actor import resolve_actor
from app.services.meeting_service import meeting_not_found
from app.services.results import MyTaskView, TaskView, my_task_view, task_view


def task_not_found() -> NotFoundError:
    return NotFoundError("TASK_NOT_FOUND", "This task no longer exists.")


def _require_creator(meeting: Meeting, actor: Actor) -> None:
    """BR-07."""
    if meeting.creator.name_key != actor.key:
        raise ForbiddenError(
            "NOT_MEETING_CREATOR",
            "Only the person who created this meeting can change its tasks.",
        )


def _require_attendee(meeting: Meeting, person_id: int) -> None:
    """BR-09."""
    if person_id not in {attendance.person_id for attendance in meeting.attendances}:
        raise invalid_field(
            "assigneeId", "Choose one of this meeting's attendees.", "ASSIGNEE_NOT_ATTENDEE"
        )


class TaskService:
    def __init__(
        self,
        tasks: TaskRepository,
        meetings: MeetingRepository,
        unit_of_work: UnitOfWork,
    ) -> None:
        self._tasks = tasks
        self._meetings = meetings
        self._unit_of_work = unit_of_work

    def create(
        self, acting_name: str | None, meeting_id: int, title: str | None, assignee_id: int
    ) -> TaskView:
        actor = resolve_actor(acting_name)
        with self._unit_of_work.write():
            meeting = self._meetings.get_with_details(meeting_id)
            if meeting is None:
                raise meeting_not_found()
            _require_creator(meeting, actor)
            clean_title = parse_title(title, TASK_TITLE_MAX_LENGTH)
            _require_attendee(meeting, assignee_id)
            task = Task(
                meeting_id=meeting.id,
                assignee_id=assignee_id,
                title=clean_title,
                status=TaskStatus.TODO.value,  # BR-11
            )
            self._tasks.add(task)
            return task_view(self._require_task(task.id), actor)

    def update(
        self,
        acting_name: str | None,
        task_id: int,
        title: str | None = None,
        assignee_id: int | None = None,
    ) -> TaskView:
        """Change the title or assignee. The status and meeting never change here."""
        actor = resolve_actor(acting_name)
        with self._unit_of_work.write():
            task = self._require_task(task_id)
            _require_creator(task.meeting, actor)
            if title is None and assignee_id is None:
                raise invalid_field("body", "Provide a title or an assignee.")
            if title is not None:
                task.title = parse_title(title, TASK_TITLE_MAX_LENGTH)
            if assignee_id is not None:
                _require_attendee(task.meeting, assignee_id)
                task.assignee_id = assignee_id
            return task_view(self._require_task(task_id), actor)

    def delete(self, acting_name: str | None, task_id: int) -> None:
        actor = resolve_actor(acting_name)
        with self._unit_of_work.write():
            task = self._require_task(task_id)
            _require_creator(task.meeting, actor)
            self._tasks.delete(task)

    def change_status(self, acting_name: str | None, task_id: int, status: str) -> TaskView:
        """BR-10 and BR-12: only the assignee, to one of the three statuses."""
        actor = resolve_actor(acting_name)
        with self._unit_of_work.write():
            task = self._require_task(task_id)
            if task.assignee.name_key != actor.key:
                raise ForbiddenError(
                    "NOT_TASK_ASSIGNEE",
                    "Only the assigned person can change this task's status.",
                )
            task.status = parse_status(status).value
            return task_view(self._require_task(task_id), actor)

    def list_for(self, acting_name: str | None) -> list[MyTaskView]:
        """BR-13: the current person's tasks and nobody else's."""
        actor = resolve_actor(acting_name)
        return [my_task_view(task, actor) for task in self._tasks.list_for_assignee(actor.key)]

    def _require_task(self, task_id: int) -> Task:
        """The task as currently saved (pending changes are written first)."""
        task = self._tasks.get_with_context(task_id)
        if task is None:
            raise task_not_found()
        return task
