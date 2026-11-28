"""Shared request and response models."""

import re
from datetime import date
from typing import Annotated, Any

from fastapi import Path
from pydantic import BaseModel, BeforeValidator, ConfigDict, Field
from pydantic.alias_generators import to_camel

# Largest integer SQLite can store.
MAX_ID = 2**63 - 1
_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


class ResponseModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel, validate_by_name=True, validate_by_alias=True
    )


class RequestModel(BaseModel):
    """Accepts camelCase fields only and rejects unknown fields."""

    model_config = ConfigDict(alias_generator=to_camel, extra="forbid")


def _strict_date(value: object) -> object:
    """Allow only YYYY-MM-DD; Pydantic would otherwise also accept timestamps."""
    if type(value) is date or (isinstance(value, str) and _ISO_DATE.fullmatch(value)):
        return value
    raise ValueError("Use a date in the form YYYY-MM-DD.")


IsoDate = Annotated[date, BeforeValidator(_strict_date)]
BodyId = Annotated[int, Field(strict=True, ge=1, le=MAX_ID)]
MeetingIdPath = Annotated[int, Path(alias="meetingId", ge=1, le=MAX_ID)]
TaskIdPath = Annotated[int, Path(alias="taskId", ge=1, le=MAX_ID)]


class Person(ResponseModel):
    id: int
    name: str


class ErrorDetail(ResponseModel):
    field: str
    message: str


class ErrorBody(ResponseModel):
    code: str
    message: str
    details: list[ErrorDetail]


class ErrorResponse(ResponseModel):
    error: ErrorBody


_ERROR_DESCRIPTIONS = {
    403: "Not allowed",
    404: "Missing",
    409: "The change conflicts with stored data",
    422: "Invalid input",
    503: "Storage is busy or unavailable",
}


def error_responses(*status_codes: int) -> dict[int | str, dict[str, Any]]:
    """OpenAPI declarations for the error statuses an operation can return."""
    return {
        code: {"model": ErrorResponse, "description": _ERROR_DESCRIPTIONS[code]}
        for code in status_codes
    }
