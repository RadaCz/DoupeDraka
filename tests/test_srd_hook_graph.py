"""CI contract: SRD hook FK graph + resolver importability."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
CI_WORKFLOW = REPO / ".github" / "workflows" / "ci.yml"
VALIDATOR = REPO / "tools" / "validate_srd_hook_graph.py"

CONTRACT_TEST_FILES = (
    "tests/test_srd_hook_graph.py",
    "tests/test_chapter_one_encounter_budget.py",
    "tests/test_mechanical_registry.py",
)


def test_hook_graph_validator_exits_zero():
    proc = subprocess.run(
        [sys.executable, str(VALIDATOR)],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr or proc.stdout


def test_validate_srd_hook_graph_importable_api():
    from tools.validate_srd_hook_graph import validate_all

    assert validate_all() == []


def test_ci_contract_bundle_lists_game_design_gates():
    text = CI_WORKFLOW.read_text(encoding="utf-8")
    assert "Pytest (contract bundle)" in text
    for rel in CONTRACT_TEST_FILES:
        assert rel in text, f"{rel} missing from ci.yml contract pytest list"