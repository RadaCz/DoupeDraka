"""Master **26** — service.py modular split guards (import graph + size)."""

from __future__ import annotations

import ast
import pathlib

import pytest

SERVICE_ROOT = pathlib.Path(__file__).resolve().parents[1] / "app" / "engine"
SERVICE_PY = SERVICE_ROOT / "service.py"
SERVICE_LINE_BUDGET = 560
FORBIDDEN_PREFIXES = ("app.api", "app.db", "app.telegram")


def _module_import_roots(path: pathlib.Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    roots: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                roots.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            roots.add(node.module)
    return roots


@pytest.mark.parametrize(
    "path",
    sorted(SERVICE_ROOT.glob("service_*.py")),
    ids=lambda p: p.name,
)
def test_service_modules_avoid_api_and_db_layers(path: pathlib.Path) -> None:
    roots = _module_import_roots(path)
    for forbidden in FORBIDDEN_PREFIXES:
        assert not any(r == forbidden or r.startswith(forbidden + ".") for r in roots), (
            f"{path.name} must not import {forbidden}"
        )


def test_service_py_under_line_budget() -> None:
    lines = SERVICE_PY.read_text(encoding="utf-8").splitlines()
    assert len(lines) <= SERVICE_LINE_BUDGET, (
        f"service.py has {len(lines)} lines; budget is {SERVICE_LINE_BUDGET}"
    )


def test_service_py_still_exports_game_engine() -> None:
    from app.engine.service import ENCOUNTER_TRIGGER, GameEngine, XP_THRESHOLD

    assert ENCOUNTER_TRIGGER == 1
    assert GameEngine is not None
    assert XP_THRESHOLD > 0