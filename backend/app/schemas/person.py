from pydantic import Field

from app.schemas.common import RequestModel


class PersonCreate(RequestModel):
    name: str = Field(description="1 to 50 characters after trimming and collapsing spaces")
