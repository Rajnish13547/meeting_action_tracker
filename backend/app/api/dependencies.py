"""Request wiring: the only module that constructs repositories and services."""

from collections.abc import Iterator
from typing import Annotated
from urllib.parse import unquote

from fastapi import Depends, Header, Request
from sqlalchemy.orm import Session

from app.core.errors import invalid_field
from app.core.unit_of_work import UnitOfWork
from app.repositories.meeting_repository import MeetingRepository
from app.repositories.person_repository import PersonRepository
from app.repositories.task_repository import TaskRepository
from app.services.meeting_service import MeetingService
from app.services.person_service import PersonService
from app.services.task_service import TaskService


def get_session(request: Request) -> Iterator[Session]:
    with request.app.state.session_factory() as session:
        yield session


# "function" scope closes the session before the response is sent, releasing its connection.
SessionDep = Annotated[Session, Depends(get_session, scope="function")]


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


def get_person_service(session: SessionDep) -> PersonService:
    return PersonService(PersonRepository(session), UnitOfWork(session))


def get_meeting_service(session: SessionDep) -> MeetingService:
    return MeetingService(
        MeetingRepository(session), PersonRepository(session), UnitOfWork(session)
    )


def get_task_service(session: SessionDep) -> TaskService:
    return TaskService(TaskRepository(session), MeetingRepository(session), UnitOfWork(session))


PersonServiceDep = Annotated[PersonService, Depends(get_person_service)]
MeetingServiceDep = Annotated[MeetingService, Depends(get_meeting_service)]
TaskServiceDep = Annotated[TaskService, Depends(get_task_service)]
