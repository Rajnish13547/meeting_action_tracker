from app.core.store import Store
from app.domain.status import TaskStatus
from app.models import Meeting, Person, Task


class TaskRepository:
    def __init__(self, store: Store) -> None:
        self._store = store

    def add(self, meeting_id: int, title: str, assignee: Person, status: TaskStatus) -> Task:
        tables = self._store.tables
        tables.last_task_id += 1
        task = Task(
            id=tables.last_task_id,
            meeting_id=meeting_id,
            title=title,
            assignee=assignee,
            status=status,
        )
        tables.tasks[task.id] = task
        return task

    def get(self, task_id: int) -> Task | None:
        return self._store.tables.tasks.get(task_id)

    def save(self, task: Task) -> None:
        """Replace the stored task that has the same ID."""
        self._store.tables.tasks[task.id] = task

    def delete(self, task: Task) -> None:
        del self._store.tables.tasks[task.id]

    def list_for_meeting(self, meeting_id: int) -> list[Task]:
        """In the order they were added."""
        return sorted(
            (task for task in self._store.tables.tasks.values() if task.meeting_id == meeting_id),
            key=lambda task: task.id,
        )

    def list_for_assignee(self, name_key: str) -> list[tuple[Task, Meeting]]:
        """A person's tasks with their meetings, by meeting date and then task."""
        meetings = self._store.tables.meetings
        found = [
            (task, meetings[task.meeting_id])
            for task in self._store.tables.tasks.values()
            if task.assignee.name_key == name_key
        ]
        return sorted(found, key=lambda pair: (pair[1].meeting_date, pair[0].id))
