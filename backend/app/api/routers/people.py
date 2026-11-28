from fastapi import APIRouter, Response, status

from app.api import mappers
from app.api.dependencies import PersonServiceDep
from app.schemas.common import Person, error_responses
from app.schemas.person import PersonCreate

router = APIRouter(tags=["people"])


@router.post(
    "/people",
    operation_id="enterName",
    summary="Record an entered name and return its saved spelling",
    responses={
        201: {"model": Person, "description": "The name was recorded"},
        **error_responses(409, 422, 503),
    },
)
def enter_name(body: PersonCreate, response: Response, service: PersonServiceDep) -> Person:
    view, created = service.enter(body.name)
    if created:
        response.status_code = status.HTTP_201_CREATED
    return mappers.person(view)
