"""Fixtures: the app with a fresh in-memory store, and a client."""

from collections.abc import Iterator
from urllib.parse import quote

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.store import Store
from app.main import create_app


def as_person(name: str) -> dict[str, str]:
    """The name header, encoded as the browser's encodeURIComponent would."""
    return {"X-Person-Name": quote(name, safe="")}


@pytest.fixture
def app() -> FastAPI:
    return create_app(Settings(cors_origins=""))


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def store(app: FastAPI) -> Store:
    held: Store = app.state.store
    return held
