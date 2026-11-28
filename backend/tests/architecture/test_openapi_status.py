import pytest
from fastapi import FastAPI

from tests.architecture.contract_helpers import assert_operation_matches


@pytest.mark.parametrize(
    ("method", "path"), [("put", "/tasks/{taskId}/status"), ("get", "/my-tasks")]
)
def test_operation_matches_the_contract(app: FastAPI, method: str, path: str) -> None:
    assert_operation_matches(app, method, path)
