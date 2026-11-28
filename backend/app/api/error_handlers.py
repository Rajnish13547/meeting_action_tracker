"""Turns every failure into the one error shape (plan.md "Exception handling")."""

import logging
from collections.abc import Sequence
from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.exc import TimeoutError as PoolTimeoutError
from starlette.exceptions import HTTPException

from app.core.errors import (
    DomainError,
    FieldProblem,
    ForbiddenError,
    InvalidInputError,
    NotFoundError,
)
from app.schemas.common import ErrorBody, ErrorDetail, ErrorResponse

logger = logging.getLogger(__name__)

NAME_HEADER = "x-person-name"
_DOMAIN_STATUS: dict[type[DomainError], int] = {
    InvalidInputError: 422,
    ForbiddenError: 403,
    NotFoundError: 404,
}


def _error(
    status: int, code: str, message: str, details: Sequence[FieldProblem] = ()
) -> JSONResponse:
    body = ErrorResponse(
        error=ErrorBody(
            code=code,
            message=message,
            details=[ErrorDetail(field=item.field, message=item.message) for item in details],
        )
    )
    return JSONResponse(status_code=status, content=body.model_dump(by_alias=True))


def _field_name(location: Sequence[Any]) -> str:
    parts = [str(part) for part in location]
    if len(parts) > 1 and parts[0] in {"body", "query", "path", "header"}:
        parts = parts[1:]
    return ".".join(parts)


async def _domain_error(_request: Request, error: DomainError) -> JSONResponse:
    status = _DOMAIN_STATUS.get(type(error), 422)
    return _error(status, error.code, error.message, error.details)


async def _validation_error(_request: Request, error: RequestValidationError) -> JSONResponse:
    problems = error.errors()
    if any(
        problem["type"] == "missing" and str(problem["loc"][-1]).lower() == NAME_HEADER
        for problem in problems
    ):
        return _error(422, "NAME_REQUIRED", "A name is required.")
    details = [
        FieldProblem(_field_name(problem["loc"]), str(problem["msg"])) for problem in problems
    ]
    return _error(422, "VALIDATION_ERROR", "Some information is missing or invalid.", details)


async def _http_error(_request: Request, error: HTTPException) -> JSONResponse:
    code, message = {
        404: ("NOT_FOUND", "There is nothing at this address."),
        405: ("METHOD_NOT_ALLOWED", "This action is not supported here."),
    }.get(error.status_code, ("BAD_REQUEST", "The request could not be processed."))
    response = _error(error.status_code, code, message)
    if error.headers:
        response.headers.update(error.headers)
    return response


async def _integrity_error(_request: Request, error: IntegrityError) -> JSONResponse:
    logger.warning("Integrity conflict: %s", error.orig)
    return _error(409, "CONFLICT", "The change conflicts with stored data.")


async def _storage_error(_request: Request, error: Exception) -> JSONResponse:
    logger.error("Storage unavailable: %s", error)
    return _error(503, "STORAGE_UNAVAILABLE", "Storage is busy or unavailable. Try again.")


async def _unexpected_error(_request: Request, error: Exception) -> JSONResponse:
    logger.error("Unexpected error", exc_info=error)
    return _error(500, "INTERNAL_ERROR", "Something went wrong.")


def register_error_handlers(app: FastAPI) -> None:
    handlers: list[tuple[type[Exception], Any]] = [
        (DomainError, _domain_error),
        (RequestValidationError, _validation_error),
        (HTTPException, _http_error),
        (IntegrityError, _integrity_error),
        (OperationalError, _storage_error),
        (PoolTimeoutError, _storage_error),
        (Exception, _unexpected_error),
    ]
    for exception_type, handler in handlers:
        app.add_exception_handler(exception_type, handler)
