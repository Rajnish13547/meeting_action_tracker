"""The volume check's own client (scripts/load_check.py)."""

import inspect
from typing import Any

import httpx2
import pytest
import uvicorn

from scripts import load_check


def test_idle_connections_are_dropped_before_the_server_closes_them(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Reusing a connection as the server closes it made requests fail with a reset."""
    options: dict[str, Any] = {}
    real_client = httpx2.Client

    def recording_client(**kwargs: Any) -> httpx2.Client:
        options.update(kwargs)
        return real_client(**kwargs)

    monkeypatch.setattr(httpx2, "Client", recording_client)
    person = load_check.VirtualPerson(1, "http://127.0.0.1:1", 0.2, load_check.Results())
    person.client.close()

    server_timeout = inspect.signature(uvicorn.Config).parameters["timeout_keep_alive"].default
    assert "limits" in options
    # At least a second of margin, so a request is never sent as the connection closes.
    assert options["limits"].keepalive_expiry <= server_timeout - 1
