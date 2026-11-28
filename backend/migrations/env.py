"""Alembic environment. Uses the application's engine factory and settings."""

from alembic import context

from app.core.config import Settings
from app.core.database import create_db_engine
from app.models import Base


def run_migrations() -> None:
    url = context.config.attributes.get("database_url") or Settings().database_url
    engine = create_db_engine(url)
    try:
        with engine.connect() as connection:
            context.configure(
                connection=connection, target_metadata=Base.metadata, render_as_batch=True
            )
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()


if context.is_offline_mode():
    raise RuntimeError("Offline migrations are not supported.")

run_migrations()
