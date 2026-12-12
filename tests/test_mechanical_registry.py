"""CI contract: Chapter One mechanical registry grep verify."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
VERIFY = REPO / "tools" / "verify_mechanical_registry.py"
REGISTRY = REPO / "data" / "design" / "chapter_one_registry.yaml"


def test_registry_file_exists():
    assert REGISTRY.is_file()
    text = REGISTRY.read_text(encoding="utf-8")
    assert "mechanical_registry_v1" in text


def test_verify_mechanical_registry_exits_zero():
    proc = subprocess.run(
        [sys.executable, str(VERIFY)],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr or proc.stdout


def test_registry_api_empty_errors():
    from tools.verify_mechanical_registry import validate_registry

    assert validate_registry(REGISTRY) == []