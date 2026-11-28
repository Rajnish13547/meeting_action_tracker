"""Errors raised by the domain and service layers."""

from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True)
class FieldProblem:
    field: str
    message: str


class DomainError(Exception):
    def __init__(self, code: str, message: str, details: Sequence[FieldProblem] = ()) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = tuple(details)


class InvalidInputError(DomainError):
    """The input is not acceptable."""


class ForbiddenError(DomainError):
    """The acting person may not do this."""


class NotFoundError(DomainError):
    """The record does not exist."""


def invalid_field(field: str, message: str, code: str = "VALIDATION_ERROR") -> InvalidInputError:
    return InvalidInputError(code, message, [FieldProblem(field, message)])
