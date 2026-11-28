"""Length limits and text rules shared by services and database checks."""

import unicodedata
from datetime import date

from app.core.errors import invalid_field

NAME_MAX_LENGTH = 50
MEETING_TITLE_MAX_LENGTH = 120
TASK_TITLE_MAX_LENGTH = 200


def has_unsafe_characters(value: str) -> bool:
    """True for control characters (other than whitespace) and unpaired surrogates."""
    return any(unicodedata.category(char) in {"Cc", "Cs"} and not char.isspace() for char in value)


def parse_title(raw: str | None, max_length: int, field: str = "title") -> str:
    title = (raw or "").strip()
    if not title:
        raise invalid_field(field, "A title is required.")
    if len(title) > max_length:
        raise invalid_field(field, f"The title must be at most {max_length} characters.")
    if has_unsafe_characters(title):
        raise invalid_field(field, "The title contains characters that cannot be saved.")
    return title


def require_date(value: date | None, field: str = "date") -> date:
    if not isinstance(value, date):
        raise invalid_field(field, "A date is required.")
    return value
