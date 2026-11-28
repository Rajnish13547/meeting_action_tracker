"""The single name rule used for entry, attendees, and permission checks (data-model.md)."""

import unicodedata
from dataclasses import dataclass

from app.core.errors import invalid_field
from app.domain.text import NAME_MAX_LENGTH, has_unsafe_characters


@dataclass(frozen=True)
class Actor:
    """A parsed name: the spelling to display and the key used for matching."""

    name: str
    key: str


def tidy_name(raw: str) -> str:
    """Trim, and collapse each run of whitespace to one space."""
    return " ".join(raw.split())


def match_key(display_name: str) -> str:
    folded = unicodedata.normalize("NFC", display_name).casefold()
    return unicodedata.normalize("NFC", folded)


def parse_name(raw: str | None, field: str = "name") -> Actor:
    display = tidy_name(raw or "")
    if not display:
        raise invalid_field(field, "A name is required.", "NAME_REQUIRED")
    if has_unsafe_characters(display):
        raise invalid_field(
            field, "The name contains characters that cannot be saved.", "INVALID_NAME"
        )
    if len(display) > NAME_MAX_LENGTH:
        raise invalid_field(
            field, f"A name must be at most {NAME_MAX_LENGTH} characters.", "INVALID_NAME"
        )
    return Actor(name=display, key=match_key(display))
