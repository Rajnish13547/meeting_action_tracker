"""Layer import rules (plan.md "Layers and dependency rules", constitution principle III)."""

import ast
from pathlib import Path

import pytest

from app.core.config import BACKEND_DIR

APP = BACKEND_DIR / "app"
WEB = ("fastapi", "starlette", "app.api", "app.schemas")

# directory or file -> module prefixes it must not import
RULES: dict[str, tuple[str, ...]] = {
    "api/routers": ("app.repositories", "app.models", "sqlalchemy", "app.core.database"),
    "api/mappers.py": ("app.repositories", "app.models", "sqlalchemy", "app.core.database"),
    "services": (*WEB, "sqlalchemy"),
    "repositories": (*WEB, "app.services"),
    "domain": (*WEB, "sqlalchemy", "app.services", "app.repositories", "app.models"),
    "models": (*WEB, "app.services", "app.repositories"),
    "schemas": ("app.repositories", "app.services", "app.models", "sqlalchemy"),
}


def imported_modules(path: Path) -> set[str]:
    modules: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, f"Use absolute imports in {path}"
            if node.module:
                modules.add(node.module)
                modules.update(f"{node.module}.{alias.name}" for alias in node.names)
    return modules


def python_files(target: str) -> list[Path]:
    path = APP / target
    if path.suffix == ".py":
        return [path] if path.exists() else []
    return sorted(path.rglob("*.py"))


@pytest.mark.parametrize("target", sorted(RULES))
def test_layer_imports(target: str) -> None:
    violations = [
        f"{path.relative_to(APP)} imports {module}"
        for path in python_files(target)
        for module in sorted(imported_modules(path))
        for banned in RULES[target]
        if module == banned or module.startswith(f"{banned}.")
    ]
    assert violations == []
