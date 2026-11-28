from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Person


class PersonRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def get_by_key(self, name_key: str) -> Person | None:
        return self._session.scalars(
            select(Person).where(Person.name_key == name_key)
        ).one_or_none()

    def add(self, person: Person) -> Person:
        self._session.add(person)
        self._session.flush()
        return person
