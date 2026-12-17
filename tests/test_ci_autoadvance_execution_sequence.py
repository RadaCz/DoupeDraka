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


@pytest.mark.parametrize(
    ("origin_tip", "reason"),
    [("a" * 40, "does not match"), (None, "tip unavailable")],
)
def test_dry_run_cli_skips_when_sha_unverified(monkeypatch, capsys, origin_tip, reason):
    """CLI must reject an unverified SHA before contacting GitHub."""
    from types import SimpleNamespace

    mod = _load_mod()

    def unexpected(*args, **kwargs):
        pytest.fail("unverified SHA must not reach CI or stability checks")

    monkeypatch.setattr(
        mod, "_load_agent_gates",
        lambda: SimpleNamespace(
            _origin_tip_sha=lambda: origin_tip,
            _latest_ci_conclusion=unexpected,
        ),
    )
    monkeypatch.setattr(mod.subprocess, "run", unexpected)
    monkeypatch.setattr(
        sys, "argv",
        [str(SCRIPT), "--head-sha", "0" * 40, "--dry-run", "--no-require-ci-success"],
    )
    assert mod.main() == 2
    stderr = capsys.readouterr().err
    assert "SKIP" in stderr
    assert reason in stderr


def test_ci_verify_matrix_detects_docs_only_skip(monkeypatch):
    mod_gates = importlib.util.spec_from_file_location(
        "agent_gates_matrix",
        REPO / "tools" / "agent_gates.py",
    )
    assert mod_gates and mod_gates.loader
    gates = importlib.util.module_from_spec(mod_gates)
    mod_gates.loader.exec_module(gates)

    def _run(_sha: str):
        return {"databaseId": 1, "headSha": "a" * 40, "status": "completed", "conclusion": "success"}

    def _jobs(_run_id: int):
        return [{"name": "contracts", "conclusion": "success"}, {"name": "backend", "conclusion": "skipped"}]

    monkeypatch.setattr(gates, "_latest_ci_run_for_sha", _run)
    monkeypatch.setattr(gates, "_ci_jobs_for_run", _jobs)
    assert gates._ci_verify_matrix_executed("a" * 40) is False


def test_ci_autoadvance_docs_only_uses_ancestor_basis(monkeypatch):
    mod_gates = importlib.util.spec_from_file_location(
        "agent_gates_docs_basis",
        REPO / "tools" / "agent_gates.py",
    )
    assert mod_gates and mod_gates.loader
    gates = importlib.util.module_from_spec(mod_gates)
    mod_gates.loader.exec_module(gates)

    tip = "c" * 40
    basis = gates.SEED_FULL_MATRIX_GREEN_SHA

    monkeypatch.setattr(gates, "_ci_verify_matrix_executed", lambda sha: False if sha == tip else True)
    monkeypatch.setattr(
        gates,
        "ensure_last_full_matrix_green_record",
        lambda: {
            "sha": basis,
            "source": "owner_seed_texera",
            "matrix_verified": True,
            "run_id": gates.SEED_FULL_MATRIX_GREEN_RUN_ID,
        },
    )
    monkeypatch.setattr(gates, "_git_is_ancestor", lambda anc, desc: anc == basis and desc == tip)

    ok, reason, basis_sha = gates.ci_autoadvance_matrix_verification(tip)
    assert ok is True
    assert reason == "docs_only_ancestor_seed"
    assert basis_sha == basis


def test_ci_autoadvance_docs_only_rejects_without_ancestor(monkeypatch):
    mod_gates = importlib.util.spec_from_file_location(
        "agent_gates_docs_reject",
        REPO / "tools" / "agent_gates.py",
    )
    assert mod_gates and mod_gates.loader
    gates = importlib.util.module_from_spec(mod_gates)
    mod_gates.loader.exec_module(gates)

    tip = "d" * 40
    monkeypatch.setattr(gates, "_ci_verify_matrix_executed", lambda _sha: False)
    monkeypatch.setattr(
        gates,
        "ensure_last_full_matrix_green_record",
        lambda: {"sha": gates.SEED_FULL_MATRIX_GREEN_SHA, "matrix_verified": True},
    )
    monkeypatch.setattr(gates, "_git_is_ancestor", lambda _anc, _desc: False)

    ok, reason, _basis = gates.ci_autoadvance_matrix_verification(tip)
    assert ok is False
    assert reason == "basis_not_ancestor_of_tip"


def test_ci_verify_matrix_requires_backend_success(monkeypatch):
    mod_gates = importlib.util.spec_from_file_location(
        "agent_gates_matrix2",
        REPO / "tools" / "agent_gates.py",
    )
    assert mod_gates and mod_gates.loader
    gates = importlib.util.module_from_spec(mod_gates)
    mod_gates.loader.exec_module(gates)

    monkeypatch.setattr(
        gates,
        "_latest_ci_run_for_sha",
        lambda _sha: {"databaseId": 2, "headSha": "b" * 40, "status": "completed", "conclusion": "success"},
    )
    monkeypatch.setattr(
        gates,
        "_ci_jobs_for_run",
        lambda _run_id: [{"name": "backend", "conclusion": "success"}, {"name": "e2e-deps", "conclusion": "success"}],
    )
    assert gates._ci_verify_matrix_executed("b" * 40) is True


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
    assert payload["namespace"] == "cursor"
    assert payload["toolName"] == "Task"
    args = payload["arguments"]
    assert args["subagent_type"] == "nightly-game-dev"
    assert args["model"] == "composer-2.5"
    assert args["description"] == "SRD race tranche 6 layer"
    assert "extract_srd51_race_layer" in args["prompt"]
    assert "races ONLY" in args["prompt"]