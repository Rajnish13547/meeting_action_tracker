from app.core.store import Store
from app.models import Person


class PersonRepository:
    def __init__(self, store: Store) -> None:
        self._store = store

    def get_by_key(self, name_key: str) -> Person | None:
        tables = self._store.tables
        person_id = tables.person_ids_by_key.get(name_key)
        return None if person_id is None else tables.people[person_id]

    def add(self, name: str, name_key: str) -> Person:
        tables = self._store.tables
        tables.last_person_id += 1
        person = Person(id=tables.last_person_id, name=name, name_key=name_key)
        tables.people[person.id] = person
        tables.person_ids_by_key[name_key] = person.id
        return person
