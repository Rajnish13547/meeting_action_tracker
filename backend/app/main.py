"""Application factory."""

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.error_handlers import register_error_handlers
from app.api.routers import meetings, people, tasks
from app.core.config import API_PREFIX, Settings
from app.core.store import Store


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings()

    app = FastAPI(
        title="Meeting Action Tracker API",
        version="1.0.0",
        description=(
            "Shared meetings and tasks. The X-Person-Name header identifies who is acting. "
            "It is not authentication: any caller can send any name."
        ),
    )
    # All data lives here, in this process, and is lost when it stops.
    app.state.store = Store()
    register_error_handlers(app)
    if settings.allowed_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.allowed_origins,
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
            allow_headers=["Content-Type", "X-Person-Name"],
        )

    api = APIRouter(prefix=API_PREFIX)
    api.include_router(people.router)
    api.include_router(meetings.router)
    api.include_router(tasks.router)
    app.include_router(api)
    return app


app = create_app()
