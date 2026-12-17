"""Mechanical agent-skill gates — clean-commit classifier."""

import importlib.util

import pytest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
GATES_PATH = REPO / "tools" / "agent_gates.py"


def _load_gates():
    spec = importlib.util.spec_from_file_location("agent_gates", GATES_PATH)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def test_primary_commit_class_separates_ui_and_harness():
    g = _load_gates()
    assert g.primary_commit_class("frontend/src/App.tsx") == "product-ui"
    assert g.primary_commit_class("frontend/e2e/foo.spec.ts") == "harness-ci"
    assert g.primary_commit_class(".agent/docs-buffer/docs/STATE.md") == "docs-rules"
    assert g.primary_commit_class("AGENT_CONTRACT.md") == "docs-rules"
    assert g.primary_commit_class(".cursor/agents/nightly-game-dev.md") == "docs-rules"
    assert g.primary_commit_class("design/chapter-1-integrated-pass.md") == "docs-rules"
    assert g.primary_commit_class("tools/one_push_policy.py") == "harness-ci"
    assert g.primary_commit_class("tools/assert-project-runtime.mjs") == "harness-ci"
    assert g.primary_commit_class("tests/test_one_push_policy.py") == "harness-ci"


def test_clean_commit_logic_flags_mixed_classes():
    g = _load_gates()
    paths = ["frontend/src/a.tsx", "frontend/e2e/b.spec.ts"]
    classes = {g.primary_commit_class(p) for p in paths}
    assert len(classes) > 1


def test_clean_commit_rejects_state_only_staging(monkeypatch, capsys):
    import argparse

    g = _load_gates()
    monkeypatch.setattr(
        g,
        "staged_paths",
        lambda: ["docs/NIGHTLY_DEVELOPMENT_STATE.md"],
    )
    with pytest.raises(SystemExit) as exc_info:
        g.cmd_clean_commit(argparse.Namespace())
    assert exc_info.value.code == 1
    error = capsys.readouterr().err
    assert "docs-state-only" in error
    assert "owner directive" in error


def test_clean_commit_rejects_state_with_docs_rules_only(monkeypatch, capsys):
    import argparse

    g = _load_gates()
    monkeypatch.setattr(
        g,
        "staged_paths",
        lambda: ["docs/NIGHTLY_DEVELOPMENT_STATE.md", "docs/CI_AND_QUEUE_FOUNDATION.md"],
    )
    with pytest.raises(SystemExit) as exc_info:
        g.cmd_clean_commit(argparse.Namespace())
    assert exc_info.value.code == 1
    assert "docs-state-only" in capsys.readouterr().err


def test_reject_docs_rules_only_staging_blocks_rules_alone():
    g = _load_gates()
    with pytest.raises(SystemExit) as exc_info:
        g.reject_docs_rules_only_staging([".cursor/rules/clean-commits.mdc"])
    assert exc_info.value.code == 1


def test_clean_commit_rejects_docs_rules_only_staging(monkeypatch, capsys):
    import argparse

    g = _load_gates()
    monkeypatch.setattr(
        g,
        "staged_paths",
        lambda: ["AGENT_CONTRACT.md", "docs/HANDOFF_TEMPLATE.md"],
    )
    with pytest.raises(SystemExit) as exc_info:
        g.cmd_clean_commit(argparse.Namespace())
    assert exc_info.value.code == 1
    error = capsys.readouterr().err
    assert "docs-rules-only" in error
    assert "owner directive" in error


def test_reject_docs_rules_only_allows_with_product_ui():
    g = _load_gates()
    g.reject_docs_rules_only_staging(
        [".cursor/rules/clean-commits.mdc", "frontend/src/App.tsx"]
    )


def test_clean_commit_allows_state_with_product_ui(monkeypatch):
    import argparse

    g = _load_gates()
    monkeypatch.setattr(
        g,
        "staged_paths",
        lambda: ["docs/NIGHTLY_DEVELOPMENT_STATE.md", "frontend/src/App.tsx"],
    )
    monkeypatch.setattr(g, "cmd_queue_dod_require", lambda _ns: 0)
    monkeypatch.setattr(g, "cmd_backend_surface", lambda _ns: 0)
    assert g.cmd_clean_commit(argparse.Namespace()) == 0


def test_clean_commit_allows_docs_rules_carry_with_engine(monkeypatch):
    """Product GDD / CONTENT may ride with engine — docs-rules-only stays blocked."""
    import argparse

    g = _load_gates()
    monkeypatch.setattr(
        g,
        "staged_paths",
        lambda: ["design/GDD.md", "app/engine/service.py"],
    )
    monkeypatch.setattr(g, "cmd_queue_dod_require", lambda _ns: 0)
    monkeypatch.setattr(g, "cmd_backend_surface", lambda _ns: 0)
    assert g.cmd_clean_commit(argparse.Namespace()) == 0
    classes = g.staged_commit_classes(
        ["design/GDD.md", "docs/CONTENT.md", "app/engine/service.py"]
    )
    assert list(classes.keys()) == ["engine-backend"]


def test_stages_backend_surface_detects_alembic_and_api():
    g = _load_gates()
    assert g.stages_backend_surface(["alembic/versions/v007_foo.py"])
    assert g.stages_backend_surface(["app/api.py"])
    assert not g.stages_backend_surface(["app/engine/service.py"])


def test_verify_alembic_revision_uniqueness_passes_on_tip():
    g = _load_gates()
    assert g.verify_alembic_revision_uniqueness() == []


def test_run_backend_surface_checks_passes_on_tip():
    g = _load_gates()
    assert g.run_backend_surface_checks() == []


def test_backend_surface_ci_mode_runs_without_staged_paths(monkeypatch):
    g = _load_gates()
    import argparse

    monkeypatch.setattr(g, "staged_paths", lambda: [])
    assert g.cmd_backend_surface(argparse.Namespace(ci=True)) == 0


def test_queue_dod_contracts_cover_items_17_through_30():
    g = _load_gates()
    import argparse

    assert g.cmd_queue_dod_contracts(argparse.Namespace()) == 0
    assert len(g.QUEUE_DOD_ITEM_IDS) == 14


def test_queue_dod_does_not_include_structural_items_11_16():
    import json

    data = json.loads((REPO / "docs" / "queue-dod-contracts.json").read_text(encoding="utf-8"))
    assert data["item_range"] == "17-30"
    for n in ("11", "12", "13", "14", "15", "16"):
        assert n not in data["items"]


def test_queue_dod_blocks_unstamped_product_path(monkeypatch):
    g = _load_gates()
    import argparse

    monkeypatch.setattr(g, "staged_paths", lambda: ["frontend/src/screens/Foo.tsx"])
    if g.DOD_STAMP_PATH.is_file():
        g.DOD_STAMP_PATH.unlink()
    try:
        with pytest.raises(SystemExit):
            g.cmd_queue_dod_require(argparse.Namespace())
    finally:
        pass


def test_queue_dod_allows_ci_yml_without_stamp(monkeypatch):
    g = _load_gates()
    import argparse

    monkeypatch.setattr(g, "staged_paths", lambda: [".github/workflows/ci.yml"])
    assert g.cmd_queue_dod_require(argparse.Namespace()) == 0


@pytest.mark.parametrize(
    "conclusion", ["failure", "timed_out", "action_required", "startup_failure"]
)
def test_stability_gate_blocks_product_changes_after_ci_failure(monkeypatch, conclusion, capsys):
    g = _load_gates()
    import argparse

    monkeypatch.setattr(g, "_origin_tip_sha", lambda: "a" * 40)
    monkeypatch.setattr(g, "_latest_ci_conclusion", lambda _sha: conclusion)
    monkeypatch.setattr(g, "working_tree_paths", lambda: ["frontend/src/App.tsx"])

    with pytest.raises(SystemExit) as exc_info:
        g.cmd_stability_gate(argparse.Namespace(working_tree=True))
    assert exc_info.value.code == 1
    assert "stability-gate BLOCK" in capsys.readouterr().err


def test_stability_gate_allows_successful_ci(monkeypatch):
    g = _load_gates()
    import argparse

    monkeypatch.setattr(g, "_origin_tip_sha", lambda: "a" * 40)
    monkeypatch.setattr(g, "_latest_ci_conclusion", lambda _sha: "success")
    monkeypatch.setattr(g, "working_tree_paths", lambda: ["frontend/src/App.tsx"])
    assert g.cmd_stability_gate(argparse.Namespace(working_tree=True)) == 0


def test_stability_gate_continues_while_ci_is_running(monkeypatch, capsys):
    g = _load_gates()
    import argparse

    monkeypatch.setattr(g, "_origin_tip_sha", lambda: "a" * 40)
    monkeypatch.setattr(g, "_latest_ci_conclusion", lambda _sha: "in_progress")
    monkeypatch.setattr(g, "working_tree_paths", lambda: ["frontend/src/App.tsx"])
    assert g.cmd_stability_gate(argparse.Namespace(working_tree=True)) == 0
    assert "in progress" in capsys.readouterr().out


@pytest.mark.parametrize(
    "conclusion", [None, "unknown", "cancelled", "skipped", "neutral"]
)
def test_stability_gate_continues_from_verified_green_ancestor(monkeypatch, conclusion, capsys):
    g = _load_gates()
    import argparse

    monkeypatch.setattr(g, "_origin_tip_sha", lambda: "a" * 40)
    monkeypatch.setattr(g, "_latest_ci_conclusion", lambda _sha: conclusion)
    monkeypatch.setattr(g, "working_tree_paths", lambda: ["frontend/src/App.tsx"])
    monkeypatch.setattr(g, "ensure_last_full_matrix_green_record", lambda: {"sha": "b" * 40})
    monkeypatch.setattr(g, "_git_is_ancestor", lambda _base, _tip: True)
    assert g.cmd_stability_gate(argparse.Namespace(working_tree=True)) == 0
    output = capsys.readouterr().out
    if conclusion is None:
        assert "status unavailable" in output
    else:
        assert "verified green ancestor" in output


@pytest.mark.parametrize(
    "conclusion", [None, "unknown", "cancelled", "skipped", "neutral", "stale"]
)
def test_stability_gate_continues_without_a_verified_green_ancestor(monkeypatch, conclusion, capsys):
    g = _load_gates()
    import argparse

    monkeypatch.setattr(g, "_origin_tip_sha", lambda: "a" * 40)
    monkeypatch.setattr(g, "_latest_ci_conclusion", lambda _sha: conclusion)
    monkeypatch.setattr(g, "working_tree_paths", lambda: ["frontend/src/App.tsx"])
    monkeypatch.setattr(g, "ensure_last_full_matrix_green_record", lambda: {"sha": "b" * 40})
    monkeypatch.setattr(g, "_git_is_ancestor", lambda _base, _tip: False)
    assert g.cmd_stability_gate(argparse.Namespace(working_tree=True)) == 0
    assert "without claiming green" in capsys.readouterr().out


def test_stability_gate_does_not_let_green_ancestor_mask_a_failed_tip(monkeypatch, capsys):
    g = _load_gates()
    import argparse

    monkeypatch.setattr(g, "_origin_tip_sha", lambda: "a" * 40)
    monkeypatch.setattr(g, "_latest_ci_conclusion", lambda _sha: "failure")
    monkeypatch.setattr(g, "working_tree_paths", lambda: ["frontend/src/App.tsx"])
    monkeypatch.setattr(g, "ensure_last_full_matrix_green_record", lambda: {"sha": "b" * 40})
    monkeypatch.setattr(g, "_git_is_ancestor", lambda _base, _tip: True)
    with pytest.raises(SystemExit) as exc_info:
        g.cmd_stability_gate(argparse.Namespace(working_tree=True))
    assert exc_info.value.code == 1
    error = capsys.readouterr().err
    assert "CI run failed" in error
    assert "conclusion=failure" in error


def test_stability_gate_allows_harness_repair_while_ci_is_unknown(monkeypatch):
    g = _load_gates()
    import argparse

    monkeypatch.setattr(g, "_origin_tip_sha", lambda: "a" * 40)
    monkeypatch.setattr(g, "_latest_ci_conclusion", lambda _sha: None)
    monkeypatch.setattr(g, "working_tree_paths", lambda: ["tools/agent_gates.py"])
    assert g.cmd_stability_gate(argparse.Namespace(working_tree=True)) == 0


def test_cost_push_blocks_local_repro_after_head_changes_and_stage_is_empty(monkeypatch, tmp_path, capsys):
    import argparse
    import json

    g = _load_gates()
    recorded_sha = "a" * 40
    current_sha = "b" * 40
    assert recorded_sha != current_sha
    marker = tmp_path / "agent-local-repro.json"
    marker.write_text(
        json.dumps(
            {
                "failure_class": "cellar-journey",
                "command": "python -m pytest tests/test_cellar_panel.py -q",
                "head_sha": recorded_sha,
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(g, "LOCAL_REPRO_PATH", marker)
    monkeypatch.setattr(g, "cmd_docs_buffer_local", lambda _ns: 0)
    monkeypatch.setattr(g, "_unpushed_frontend_src_touched", lambda: False)
    monkeypatch.setattr(g, "staged_paths", lambda: [])
    monkeypatch.setattr(
        g,
        "_run",
        lambda _cmd, **_: __import__("subprocess").CompletedProcess(_cmd, 0, stdout=current_sha),
    )

    with pytest.raises(SystemExit) as exc_info:
        g.cmd_cost_push(argparse.Namespace())
    assert exc_info.value.code == 1
    assert "new HEAD or empty staging area does not prove it is fixed" in capsys.readouterr().err


def test_cost_push_fails_closed_for_unreadable_local_repro_marker(monkeypatch, tmp_path, capsys):
    import argparse

    g = _load_gates()
    marker = tmp_path / "agent-local-repro.json"
    marker.write_text("{broken", encoding="utf-8")
    monkeypatch.setattr(g, "LOCAL_REPRO_PATH", marker)
    monkeypatch.setattr(g, "cmd_docs_buffer_local", lambda _ns: 0)
    monkeypatch.setattr(g, "_unpushed_frontend_src_touched", lambda: False)

    with pytest.raises(SystemExit) as exc_info:
        g.cmd_cost_push(argparse.Namespace())
    assert exc_info.value.code == 1
    assert "marker is unreadable" in capsys.readouterr().err


def test_pre_commit_does_not_run_push_gates(monkeypatch):
    import argparse

    g = _load_gates()
    monkeypatch.setattr(g, "cmd_open_intent_architecture", lambda _ns: 0)
    monkeypatch.setattr(g, "cmd_clean_commit", lambda _ns: 0)
    monkeypatch.setattr(g, "cmd_cost_push", lambda _ns: pytest.fail("push gate ran during commit"))
    assert g.cmd_pre_commit(argparse.Namespace()) == 0


def test_open_intent_architecture_gate_passes_on_tip():
    g = _load_gates()
    import argparse

    assert g.verify_open_intent_hook_allowlist() == []
    assert g.cmd_open_intent_architecture(argparse.Namespace()) == 0


def test_unpushed_frontend_fail_closed_when_origin_tip_missing(monkeypatch):
    g = _load_gates()
    monkeypatch.setattr(g, "_origin_tip_sha", lambda: None)
    assert g._unpushed_frontend_src_touched() is True


def test_cost_push_allows_integration_after_verified_marker_is_removed(monkeypatch, tmp_path):
    import argparse

    g = _load_gates()
    marker = tmp_path / "agent-local-repro.json"
    marker.write_text("{}", encoding="utf-8")
    marker.unlink()
    monkeypatch.setattr(g, "LOCAL_REPRO_PATH", marker)
    monkeypatch.setattr(g, "cmd_docs_buffer_local", lambda _ns: 0)
    monkeypatch.setattr(g, "_unpushed_frontend_src_touched", lambda: False)
    assert g.cmd_cost_push(argparse.Namespace()) == 0


def test_coordinator_task_validate_gate_rejects_bad_payload():
    import json
    import subprocess
    import sys

    bad = json.dumps(
        {"namespace": "cursor", "toolName": "Task", "arguments": {"description": "x"}}
    )
    proc = subprocess.run(
        [sys.executable, str(REPO / "tools" / "agent_gates.py"), "coordinator-task-validate", "-"],
        input=bad,
        capture_output=True,
        text=True,
        cwd=REPO,
    )
    assert proc.returncode != 0
    assert proc.stderr
