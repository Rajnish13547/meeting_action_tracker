from datetime import date

import pytest

from app.core.errors import InvalidInputError
from app.domain.names import match_key, parse_name
from app.domain.status import TaskStatus, parse_status
from app.domain.text import (
    MEETING_TITLE_MAX_LENGTH,
    NAME_MAX_LENGTH,
    parse_title,
    require_date,
)


@pytest.mark.parametrize("raw", ["rahul", "RAHUL", "  Rahul  ", "rAhUl"])
def test_names_differing_in_case_or_outer_spaces_match(raw: str) -> None:
    assert parse_name(raw).key == parse_name("Rahul").key


def test_repeated_whitespace_is_collapsed_in_display_and_key() -> None:
    parsed = parse_name("  Mary \t  Ann  ")
    assert parsed.name == "Mary Ann"
    assert parsed.key == parse_name("mary ann").key
    assert parsed.key != parse_name("maryann").key


def test_display_spelling_is_kept_as_typed() -> None:
    assert parse_name("McKenzie O'Neil").name == "McKenzie O'Neil"


@pytest.mark.parametrize("name", ["Zoë", "José", "रवि", "さくら", "<b>Bob</b>", "100% Pat"])
def test_accented_non_latin_and_symbol_names_are_accepted_intact(name: str) -> None:
    assert parse_name(name).name == name


def test_composed_and_decomposed_accents_match() -> None:
    assert match_key("José") == match_key("José")


def test_non_ascii_case_is_ignored() -> None:
    assert parse_name("ÉLODIE").key == parse_name("élodie").key


@pytest.mark.parametrize("raw", [None, "", "   ", "\t\n"])
def test_blank_name_is_required(raw: str | None) -> None:
    with pytest.raises(InvalidInputError) as caught:
        parse_name(raw)
    assert caught.value.code == "NAME_REQUIRED"


@pytest.mark.parametrize("raw", ["Bo\x00b", "Bo\x07b", "Bo\ud800b", "x" * (NAME_MAX_LENGTH + 1)])
def test_unsafe_or_long_names_are_invalid(raw: str) -> None:
    with pytest.raises(InvalidInputError) as caught:
        parse_name(raw)
    assert caught.value.code == "INVALID_NAME"


def test_name_length_is_measured_after_tidying() -> None:
    name = "x" * NAME_MAX_LENGTH
    assert parse_name(f"   {name}   ").name == name


def test_title_is_trimmed_and_limited() -> None:
    assert parse_title("  Plan  ", MEETING_TITLE_MAX_LENGTH) == "Plan"
    assert parse_title("x" * MEETING_TITLE_MAX_LENGTH, MEETING_TITLE_MAX_LENGTH)
    for bad in [None, "", "   ", "x" * (MEETING_TITLE_MAX_LENGTH + 1), "a\x00b", "a\udfffb"]:
        with pytest.raises(InvalidInputError) as caught:
            parse_title(bad, MEETING_TITLE_MAX_LENGTH)
        assert caught.value.details[0].field == "title"


def test_date_is_required() -> None:
    assert require_date(date(2026, 9, 10)) == date(2026, 9, 10)
    with pytest.raises(InvalidInputError):
        require_date(None)


def test_status_parsing() -> None:
    assert parse_status("IN_PROGRESS") is TaskStatus.IN_PROGRESS
    with pytest.raises(InvalidInputError) as caught:
        parse_status("DONE")
    assert caught.value.details[0].field == "status"
