"""CI autoadvance — EXECUTION_SEQUENCE parse + dry-run (no gh / no spawn)."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "tools" / "ci_autoadvance_execution_sequence.py"
SNIPPET = REPO / "tests" / "fixtures" / "execution_sequence_autoadvance_snippet.md"


def _load_mod():
    name = "ci_autoadvance_execution_sequence"
    spec = importlib.util.spec_from_file_location(name, SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_parse_snippet_finds_first_actionable_row():
    mod = _load_mod()
    text = SNIPPET.read_text(encoding="utf-8")
    rows = mod.parse_execution_sequence_table(text)
    nums = [r.table_num for r in rows]
    assert nums == [5, 6, 7]
    pending = mod.first_pending_srd_row(rows)
    assert pending is not None
    assert pending.table_num == 5
    assert "race" in pending.title.lower() or "rasy" in pending.title.lower()


def test_tranche_meta_covers_srd_import_rows():
    mod = _load_mod()
    for row in range(5, 10):
        assert row in mod.TRANCHE_META


def test_inline_skill_prompt_not_empty():
    mod = _load_mod()
    p = mod._inline_prompt("skill", 7, "skills")
    assert "extract_srd51_skill_layer" in p


def test_dry_run_cli_skips_when_sha_mismatch(monkeypatch):
    """Integration: module exits 2 without matching origin tip (typical in CI)."""
    proc = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--head-sha",
            "0" * 40,
            "--dry-run",
            "--no-require-ci-success",
        ],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    assert proc.returncode == 2
    assert "SKIP" in proc.stderr or "mismatch" in proc.stderr.lower()


def test_write_payload_race_shape(monkeypatch):
    """Row 5 uses inline template when gitignored writer script is absent (CI checkout)."""
    mod = _load_mod()
    race_script = (mod.REPO / "tools" / mod.WRITER_SCRIPTS["race"]).resolve()
    real_is_file = Path.is_file

    def _is_file(self, *args, **kwargs):
        if self.resolve() == race_script:
            return False
        return real_is_file(self, *args, **kwargs)

    monkeypatch.setattr(Path, "is_file", _is_file)
    payload = mod.write_payload_for_row(5, dry_run=True)
    assert payload["subagent_type"] == "nightly-game-dev"
    assert payload["model"] == "composer-2.5"
    assert payload["description"] == "SRD race tranche 6 layer"
    assert "extract_srd51_race_layer" in payload["prompt"]
    assert "races ONLY" in payload["prompt"]