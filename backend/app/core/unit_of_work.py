"""Transaction boundary owned by services (research.md section 5)."""

from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy.orm import Session

from app.core.database import SQLITE_BEGIN_OPTION


class UnitOfWork:
    def __init__(self, session: Session) -> None:
        self._session = session

    @contextmanager
    def write(self) -> Iterator[None]:
        """Run a write transaction that commits on success and rolls back on any error.

        ``BEGIN IMMEDIATE`` takes the write lock before anything is read, so a permission check
        cannot be invalidated by another writer before the change is saved. It must therefore be
        entered before the session has run any query.
        """
        if self._session.in_transaction():
            raise RuntimeError("A write transaction must start before any query in the session.")
        try:
            self._session.connection(execution_options={SQLITE_BEGIN_OPTION: "IMMEDIATE"})
            yield
            self._session.commit()
        except BaseException:
            self._session.rollback()
            raise
