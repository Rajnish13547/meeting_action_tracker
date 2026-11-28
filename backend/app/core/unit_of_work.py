"""Transaction boundary owned by services (research.md section 5)."""

from collections.abc import Iterator
from contextlib import contextmanager

from app.core.store import Store


class UnitOfWork:
    def __init__(self, store: Store) -> None:
        self._store = store

    @contextmanager
    def read(self) -> Iterator[None]:
        """See one consistent state: no write can happen meanwhile."""
        with self._store.lock:
            yield

    @contextmanager
    def write(self) -> Iterator[None]:
        """Keep every change on success and none of them on any error.

        The lock is held for the whole block, so a permission check cannot be invalidated by
        another writer before the change is saved.
        """
        with self._store.lock:
            before = self._store.tables.copy()
            try:
                yield
            except BaseException:
                self._store.tables = before
                raise
