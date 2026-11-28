"""Request wiring: the only module that constructs repositories and services."""

from typing import Annotated
from urllib.parse import unquote

from fastapi import Depends, Header, Request

from app.core.errors import invalid_field
from app.core.store import Store
from app.core.unit_of_work import UnitOfWork
from app.repositories.meeting_repository import MeetingRepository
from app.repositories.person_repository import PersonRepository
from app.repositories.task_repository import TaskRepository
from app.services.meeting_service import MeetingService
from app.services.person_service import PersonService
from app.services.task_service import TaskService


def get_store(request: Request) -> Store:
    store: Store = request.app.state.store
    return store


StoreDep = Annotated[Store, Depends(get_store)]


def get_acting_name(
    encoded_name: Annotated[
        str,
        Header(
            alias="X-Person-Name",
            description="Current person's name, percent-encoded UTF-8.",
        ),
    ],
) -> str:
    """Decode the header only. Services validate the name (constitution principle VIII)."""
    try:
        return unquote(encoded_name, errors="strict")
    except UnicodeDecodeError:
        raise invalid_field(
            "X-Person-Name", "The name is not valid percent-encoded UTF-8.", "INVALID_NAME"
        ) from None


ActingName = Annotated[str, Depends(get_acting_name)]


def get_person_service(store: StoreDep) -> PersonService:
    return PersonService(PersonRepository(store), UnitOfWork(store))


def get_meeting_service(store: StoreDep) -> MeetingService:
    return MeetingService(
        MeetingRepository(store), PersonRepository(store), TaskRepository(store), UnitOfWork(store)
    )


def get_task_service(store: StoreDep) -> TaskService:
    return TaskService(TaskRepository(store), MeetingRepository(store), UnitOfWork(store))


PersonServiceDep = Annotated[PersonService, Depends(get_person_service)]
MeetingServiceDep = Annotated[MeetingService, Depends(get_meeting_service)]
TaskServiceDep = Annotated[TaskService, Depends(get_task_service)]
