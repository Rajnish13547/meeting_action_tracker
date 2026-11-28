from app.core.unit_of_work import UnitOfWork
from app.domain.names import Actor, parse_name
from app.models import Person
from app.repositories.person_repository import PersonRepository
from app.services.results import PersonView, person_view


def ensure_person(people: PersonRepository, name: Actor) -> tuple[Person, bool]:
    """Find a person by match key, keeping the first saved spelling, or record them.

    Returns the person and whether they were newly recorded. Call inside a write transaction.
    """
    existing = people.get_by_key(name.key)
    if existing:
        return existing, False
    return people.add(Person(name=name.name, name_key=name.key)), True


class PersonService:
    def __init__(self, people: PersonRepository, unit_of_work: UnitOfWork) -> None:
        self._people = people
        self._unit_of_work = unit_of_work

    def enter(self, raw_name: str | None) -> tuple[PersonView, bool]:
        """Record an entered name (BR-01)."""
        name = parse_name(raw_name)
        with self._unit_of_work.write():
            person, created = ensure_person(self._people, name)
            return person_view(person), created
