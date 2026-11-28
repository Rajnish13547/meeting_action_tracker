from fastapi import APIRouter, status

from app.api import mappers
from app.api.dependencies import ActingName, TaskServiceDep
from app.schemas.common import MeetingIdPath, TaskIdPath, error_responses
from app.schemas.task import MyTaskList, Task, TaskCreate, TaskStatusUpdate, TaskUpdate

router = APIRouter(tags=["tasks"])


@router.post(
    "/meetings/{meetingId}/tasks",
    operation_id="createTask",
    summary="Add a task (meeting creator only)",
    status_code=status.HTTP_201_CREATED,
    responses=error_responses(403, 404, 409, 422, 503),
)
def create_task(
    meeting_id: MeetingIdPath, body: TaskCreate, acting_name: ActingName, service: TaskServiceDep
) -> Task:
    return mappers.task(service.create(acting_name, meeting_id, body.title, body.assignee_id))


@router.patch(
    "/tasks/{taskId}",
    operation_id="updateTask",
    summary="Change title or assignee (meeting creator only); status is unchanged",
    responses=error_responses(403, 404, 409, 422, 503),
)
def update_task(
    task_id: TaskIdPath, body: TaskUpdate, acting_name: ActingName, service: TaskServiceDep
) -> Task:
    return mappers.task(service.update(acting_name, task_id, body.title, body.assignee_id))


@router.delete(
    "/tasks/{taskId}",
    operation_id="deleteTask",
    summary="Delete a task (meeting creator only)",
    status_code=status.HTTP_204_NO_CONTENT,
    responses=error_responses(403, 404, 409, 422, 503),
)
def delete_task(task_id: TaskIdPath, acting_name: ActingName, service: TaskServiceDep) -> None:
    service.delete(acting_name, task_id)


@router.put(
    "/tasks/{taskId}/status",
    operation_id="setTaskStatus",
    summary="Set a task's status (assignee only)",
    responses=error_responses(403, 404, 409, 422, 503),
)
def set_task_status(
    task_id: TaskIdPath, body: TaskStatusUpdate, acting_name: ActingName, service: TaskServiceDep
) -> Task:
    return mappers.task(service.change_status(acting_name, task_id, body.status))


@router.get(
    "/my-tasks",
    operation_id="listMyTasks",
    summary="Tasks assigned to the current name, across all meetings",
    responses=error_responses(422, 503),
)
def list_my_tasks(acting_name: ActingName, service: TaskServiceDep) -> MyTaskList:
    return mappers.my_task_list(service.list_for(acting_name))
