"""CI same-workflow gate → verify chain contracts (Texera-style queue)."""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CI_GATE = REPO / ".github" / "workflows" / "ci.yml"
CI_VERIFY_STUB = REPO / ".github" / "workflows" / "ci-verify.yml"
CI_AUTO = REPO / ".github" / "workflows" / "ci-autoadvance.yml"
AGENT_GATES = REPO / "tools" / "agent_gates.py"
PRE_COMMIT = REPO / ".githooks" / "pre-commit"
PRE_PUSH = REPO / ".githooks" / "pre-push"


def _text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_gate_workflow_includes_light_and_heavy_jobs():
    text = _text(CI_GATE)
    assert 'name: CI gate' in text
    assert "workflow_run:" not in text
    assert "one-commit-per-push" not in text
    assert "cancel-in-progress: false" in text
    assert "contracts:" in text
    assert "backend-postgres:" in text
    assert "needs.contracts.result" in text
    assert "push-range-meta:" not in text


def test_local_commit_and_push_gates_do_not_enforce_commit_count():
    gates = _text(AGENT_GATES)
    ci = _text(CI_GATE)
    assert "one-push" not in gates
    assert "MAX_COMMITS_PER_PUSH" not in gates
    assert "one-commit-per-push" not in ci
    assert "cost-push" in _text(PRE_PUSH)
    assert "cost-push" not in _text(PRE_COMMIT)


def test_verify_stub_is_manual_only_until_main_merge():
    text = _text(CI_VERIFY_STUB)
    assert 'name: CI verify' in text
    assert "workflow_dispatch:" in text
    assert "workflow_run:" not in text
    assert "backend-postgres:" not in text


def test_autoadvance_artifact_workflow_has_no_in_repo_consumer():
    assert not CI_AUTO.exists()


def test_agent_gates_ci_conclusion_targets_ci_yml():
    gates = (REPO / "tools" / "agent_gates.py").read_text(encoding="utf-8")
    assert 'CI_WORKFLOW_FILE = "ci.yml"' in gates
    assert '"--workflow=ci.yml"' in gates or "CI_WORKFLOW_FILE" in gates

def test_heavy_jobs_require_successful_classification_and_contracts():
    import re

    text = _text(CI_GATE)
    assert "needs: [changes, docs-buffer-gate]" in text
    assert "needs.contracts.result == 'skipped'" not in text
    for job in ("backend", "docker-alembic", "backend-postgres", "backend-slow", "frontend", "e2e-deps", "e2e"):
        block = re.split(r"\n  [\w-]+:\n", text.split(f"\n  {job}:\n", 1)[1], maxsplit=1)[0]
        condition = re.search(r"    if: \|\n((?:      [^\n]*\n)+)", block).group(1)
        assert "needs.changes.result == 'success'" in condition
        assert "needs.contracts.result == 'success'" in condition
        if job == "e2e":
            assert "needs.frontend.result == 'success'" in condition
            assert "needs.e2e-deps.result == 'success'" in condition
