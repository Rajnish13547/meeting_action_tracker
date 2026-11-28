from datetime import date
from typing import Any, Self

from pydantic import ConfigDict, Field, model_validator
from pydantic.json_schema import SkipJsonSchema

from app.domain.status import TaskStatus
from app.schemas.common import BodyId, Person, RequestModel, ResponseModel

TITLE_RULE = "1 to 200 characters after trimming"


def _no_default(schema: dict[str, Any]) -> None:
    schema.pop("default", None)


class TaskCreate(RequestModel):
    title: str = Field(description=TITLE_RULE)
    assignee_id: BodyId


class TaskUpdate(RequestModel):
    """At least one field; null values are not accepted."""

    model_config = ConfigDict(json_schema_extra={"minProperties": 1})

    title: str | SkipJsonSchema[None] = Field(
        default=None, description=TITLE_RULE, json_schema_extra=_no_default
    )
    assignee_id: BodyId | SkipJsonSchema[None] = Field(default=None, json_schema_extra=_no_default)

    @model_validator(mode="after")
    def _require_real_changes(self) -> Self:
        if not self.model_fields_set:
            raise ValueError("Provide a title or an assignee.")
        if any(getattr(self, name) is None for name in self.model_fields_set):
            raise ValueError("Fields cannot be null.")
        return self


class Task(ResponseModel):
    id: int
    meeting_id: int
    title: str
    assignee: Person
    status: TaskStatus
    can_change_status: bool


class TaskStatusUpdate(RequestModel):
    status: TaskStatus


class MyTask(Task):
    meeting_title: str
    meeting_date: date


class MyTaskList(ResponseModel):
    items: list[MyTask]
