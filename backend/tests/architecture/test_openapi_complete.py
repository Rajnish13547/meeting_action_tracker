from fastapi import FastAPI

from tests.architecture.contract_helpers import API_PREFIX, contract, operations


def test_the_api_has_exactly_the_operations_in_the_contract(app: FastAPI) -> None:
    generated = operations(app.openapi(), API_PREFIX)

    assert generated == operations(contract())
    assert len(generated) == 10


def test_every_generated_path_is_under_the_api_prefix(app: FastAPI) -> None:
    assert all(path.startswith(f"{API_PREFIX}/") for path in app.openapi()["paths"])
