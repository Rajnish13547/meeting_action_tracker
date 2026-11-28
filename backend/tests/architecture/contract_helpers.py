"""Compare one generated OpenAPI operation with contracts/openapi.yaml."""

from functools import cache
from typing import Any

import yaml
from fastapi import FastAPI

from app.core.config import BACKEND_DIR

CONTRACT_PATH = (
    BACKEND_DIR.parent / "specs" / "001-meeting-action-tracker" / "contracts" / "openapi.yaml"
)
HTTP_METHODS = {"get", "post", "put", "patch", "delete"}
API_PREFIX = "/api"


@cache
def contract() -> dict[str, Any]:
    document: dict[str, Any] = yaml.safe_load(CONTRACT_PATH.read_text(encoding="utf-8"))
    return document


def resolve(document: dict[str, Any], node: dict[str, Any]) -> dict[str, Any]:
    while "$ref" in node:
        target: Any = document
        for part in node["$ref"].removeprefix("#/").split("/"):
            target = target[part]
        node = target
    return node


def operations(document: dict[str, Any], prefix: str = "") -> set[tuple[str, str]]:
    return {
        (method, path.removeprefix(prefix))
        for path, item in document["paths"].items()
        for method in item
        if method in HTTP_METHODS
    }


def _parameters(document: dict[str, Any], path: str, method: str) -> set[tuple[str, str, bool]]:
    item = document["paths"][path]
    declared = [*item.get("parameters", []), *item[method].get("parameters", [])]
    resolved = (resolve(document, parameter) for parameter in declared)
    return {(p["name"], p["in"], bool(p.get("required", False))) for p in resolved}


def _shape(document: dict[str, Any], schema: dict[str, Any], depth: int = 0) -> Any:
    """Property names and required fields, following references and arrays."""
    schema = resolve(document, schema)
    if schema.get("type") == "array":
        return ["array", _shape(document, schema["items"], depth + 1)]
    if "properties" not in schema or depth > 5:
        return "value"
    return {
        "required": sorted(schema.get("required", [])),
        "properties": {
            name: _shape(document, child, depth + 1)
            for name, child in sorted(schema["properties"].items())
        },
    }


def _body_shape(document: dict[str, Any], holder: dict[str, Any]) -> Any:
    holder = resolve(document, holder)
    content = holder.get("content", {}).get("application/json")
    return None if content is None else _shape(document, content["schema"])


def assert_operation_matches(app: FastAPI, method: str, path: str) -> None:
    generated = app.openapi()
    expected = contract()
    full_path = f"{API_PREFIX}{path}"
    assert method in generated["paths"].get(full_path, {}), f"{method.upper()} {path} is missing"

    actual_op = generated["paths"][full_path][method]
    expected_op = expected["paths"][path][method]

    assert _parameters(generated, full_path, method) == _parameters(expected, path, method)
    assert set(actual_op["responses"]) == set(expected_op["responses"])
    assert _body_shape(generated, actual_op.get("requestBody", {})) == _body_shape(
        expected, expected_op.get("requestBody", {})
    )
    for status, response in expected_op["responses"].items():
        assert _body_shape(generated, actual_op["responses"][status]) == _body_shape(
            expected, response
        ), f"response {status} of {method.upper()} {path}"
