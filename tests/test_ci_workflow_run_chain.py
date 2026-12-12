"""CI gate → verify workflow_run chain contracts (Texera-style queue)."""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CI_GATE = REPO / ".github" / "workflows" / "ci.yml"
CI_VERIFY = REPO / ".github" / "workflows" / "ci-verify.yml"
CI_AUTO = REPO / ".github" / "workflows" / "ci-autoadvance.yml"


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_gate_workflow_is_push_lightweight():
    text = _text(CI_GATE)
    assert 'name: CI gate' in text
    assert "workflow_run:" not in text
    assert "one-commit-per-push:" in text
    assert "push-range-meta:" in text
    assert "cancel-in-progress: false" in text
    assert "backend-postgres:" not in text


def test_verify_workflow_triggers_on_gate_success():
    text = _text(CI_VERIFY)
    assert 'name: CI verify' in text
    assert "workflows: [CI gate]" in text
    assert "workflow_run:" in text
    assert "cancel-in-progress: false" in text
    assert "backend-postgres:" in text
    assert "github.event.workflow_run.head_sha" in text


def test_autoadvance_listens_to_verify_not_gate():
    text = _text(CI_AUTO)
    assert "workflows: [CI verify]" in text
    assert "workflows: [CI]" not in text


def test_agent_gates_ci_conclusion_targets_verify_workflow():
    gates = (REPO / "tools" / "agent_gates.py").read_text(encoding="utf-8")
    assert "ci-verify.yml" in gates