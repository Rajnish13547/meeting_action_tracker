from dataclasses import dataclass


@dataclass(frozen=True)
class Person:
    id: int
    name: str
    """The first saved spelling, for display."""
    name_key: str
    """The matching key; unique."""
