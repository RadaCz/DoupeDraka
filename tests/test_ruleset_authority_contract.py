"""CI contract: ruleset authority docs track engine constants (no gameplay edits)."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
VALIDATE = REPO / "tools" / "validate_ruleset_doc_sync.py"


def test_ruleset_authority_docs_exist():
    for rel in (
        "docs/RULESET_AUTHORITY.md",
        "docs/RULESET_STEP2_OWNER_DECISIONS.md",
        "docs/RULESET_CONTRACT_MATRIX.md",
    ):
        assert (REPO / rel).is_file(), rel


def test_validate_ruleset_doc_sync_exits_zero():
    proc = subprocess.run(
        [sys.executable, str(VALIDATE)],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr or proc.stdout


def test_engine_ruleset_constants_match_step2_contract():
    from tools.validate_ruleset_doc_sync import engine_facts

    facts = engine_facts()
    assert facts["max_mvp_level"] == 5
    assert facts["modeled_spell_count"] == 35
    assert facts["mvp_classes"] == ["cleric", "fighter", "rogue", "wizard"]
    assert facts["mvp_races"] == ["dwarf", "elf", "halfling", "human"]