from fastapi import FastAPI

from tests.architecture.contract_helpers import assert_operation_matches


def test_operation_matches_the_contract(app: FastAPI) -> None:
    assert_operation_matches(app, "get", "/previous-meetings")
