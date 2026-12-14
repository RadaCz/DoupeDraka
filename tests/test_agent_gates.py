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


def test_clean_commit_logic_flags_mixed_classes():
    g = _load_gates()
    paths = ["frontend/src/a.tsx", "frontend/e2e/b.spec.ts"]
    classes = {g.primary_commit_class(p) for p in paths}
    assert len(classes) > 1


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
