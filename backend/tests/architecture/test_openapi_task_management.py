import pytest
from fastapi import FastAPI

from tests.architecture.contract_helpers import assert_operation_matches


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("post", "/meetings/{meetingId}/tasks"),
        ("patch", "/tasks/{taskId}"),
        ("delete", "/tasks/{taskId}"),
    ],
)
def test_operation_matches_the_contract(app: FastAPI, method: str, path: str) -> None:
    assert_operation_matches(app, method, path)
