"""Docs flush buffer — classifier, gate, flush tool (CI chain preserved)."""

from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
CI_GATE_WORKFLOW = REPO / ".github" / "workflows" / "ci.yml"
FLUSH_WORKFLOW = REPO / ".github" / "workflows" / "docs-daily-flush.yml"

POLICY_PATH = REPO / "tools" / "docs_buffer_policy.py"
FLUSH_PATH = REPO / "tools" / "docs_flush.py"
GATES_PATH = REPO / "tools" / "agent_gates.py"


def _load_policy():
    spec = importlib.util.spec_from_file_location("docs_buffer_policy", POLICY_PATH)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def _load_flush():
    spec = importlib.util.spec_from_file_location("docs_flush", FLUSH_PATH)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def _load_gates():
    spec = importlib.util.spec_from_file_location("agent_gates", GATES_PATH)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def test_path_classifier_docs_and_cursor_and_root_contracts():
    p = _load_policy()
    assert p.path_is_docs_only_eligible("docs/foo.md")
    assert p.path_is_docs_only_eligible(".cursor/rules/x.mdc")
    assert p.path_is_docs_only_eligible("AGENTS.md")
    assert p.path_is_docs_only_eligible("AGENT_CONTRACT.md")
    assert not p.path_is_docs_only_eligible("app/api.py")
    assert not p.path_is_docs_only_eligible("tools/agent_gates.py")


def test_files_are_docs_only_mixed_push_is_false():
    p = _load_policy()
    assert not p.files_are_docs_only(["docs/a.md", "app/x.py"])
    assert p.files_are_docs_only(["docs/a.md", ".cursor/b.mdc"])


def test_gate_blocks_state_branch_tip_chase_only(monkeypatch):
    p = _load_policy()
    monkeypatch.setattr(p, "list_files_in_push", lambda _b, _a: [p.STATE_PATH])
    monkeypatch.setattr(
        p,
        "_git_diff_unified_zero",
        lambda _b, _a, _path: (
            "@@ -8 +8 @@\n"
            "-| **Branch tip** | `oldsha` — prior work |\n"
            "+| **Branch tip** | `newsha` — same work |\n"
        ),
    )
    err = p.check_docs_buffer_push_gate(
        ref="refs/heads/agent/nightly-development",
        before="b" * 40,
        after="c" * 40,
    )
    assert err is not None
    assert "STATE tip-chase only" in err


def test_gate_allows_substantive_state_handoff_alongside_tip_row(monkeypatch):
    p = _load_policy()
    monkeypatch.setattr(p, "list_files_in_push", lambda _b, _a: [p.STATE_PATH])
    monkeypatch.setattr(
        p,
        "_git_diff_unified_zero",
        lambda _b, _a, _path: (
            "@@ -8 +8 @@\n"
            "-| **Branch tip** | `oldsha` — prior work |\n"
            "+| **Branch tip** | `newsha` — this batch |\n"
            "@@ -18,0 +19,2 @@\n"
            "+### Integrated stage\n"
            "+Cellar routes now carry persistent risk.\n"
        ),
    )
    err = p.check_docs_buffer_push_gate(
        ref="refs/heads/agent/nightly-development",
        before="b" * 40,
        after="c" * 40,
    )
    assert err is None


def test_gate_has_no_docs_commit_order_or_subject_policy(monkeypatch):
    p = _load_policy()
    monkeypatch.setattr(
        p,
        "list_files_in_push",
        lambda _b, _a: ["docs/CI_AND_QUEUE_FOUNDATION.md", "docs/agent-skills/cost-awareness.md"],
    )
    err = p.check_docs_buffer_push_gate(
        ref="refs/heads/agent/nightly-development",
        before="b" * 40,
        after="c" * 40,
    )
    assert err is None


def test_gate_skips_non_docs_only_push(monkeypatch):
    p = _load_policy()
    monkeypatch.setattr(
        p,
        "list_files_in_push",
        lambda _b, _a: ["docs/a.md", "tests/test_x.py"],
    )
    err = p.check_docs_buffer_push_gate(
        ref="refs/heads/agent/nightly-development",
        before="b" * 40,
        after="c" * 40,
    )
    assert err is None


def test_ci_classify_subcommand_true_false():
    proc = subprocess.run(
        [
            sys.executable,
            str(POLICY_PATH),
            "ci-classify",
            "--before",
            "0" * 40,
            "--after",
            "a" * 40,
        ],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0
    assert proc.stdout.strip() == "false"


def test_deposit_and_apply_roundtrip(tmp_path, monkeypatch):
    f = _load_flush()
    buffer_root = tmp_path / ".agent" / "docs-buffer"
    monkeypatch.setattr(f, "BUFFER_ROOT", buffer_root)
    monkeypatch.setattr(f, "REPO", tmp_path)

    src_doc = tmp_path / "docs"
    src_doc.mkdir(parents=True)
    sample = src_doc / "sample.md"
    sample.write_text("buffered\n", encoding="utf-8")

    assert f.deposit(["docs/sample.md"]) == 0
    assert (buffer_root / "docs" / "sample.md").read_text(encoding="utf-8") == "buffered\n"

    sample.write_text("stale\n", encoding="utf-8")
    touched = f.apply_buffer()
    assert touched == ["docs/sample.md"]
    assert sample.read_text(encoding="utf-8") == "buffered\n"


def test_docs_buffer_ci_subcommand_exits_on_violation(monkeypatch):
    g = _load_gates()
    monkeypatch.setattr(
        g,
        "check_docs_buffer_push_gate",
        lambda **_: "docs-buffer GATE: STATE tip-chase only",
    )
    ns = argparse.Namespace(before="a" * 40, after="b" * 40)
    with pytest.raises(SystemExit):
        g.cmd_docs_buffer_ci(ns)


def test_ci_gate_yml_declares_docs_buffer_gate_job():
    text = CI_GATE_WORKFLOW.read_text(encoding="utf-8")
    assert "docs-buffer-gate:" in text
    assert "docs-buffer-ci" in text
    assert "docs_buffer_policy.py ci-classify" in text


def test_docs_buffer_flush_is_manual_and_not_a_landing_window():
    text = FLUSH_WORKFLOW.read_text(encoding="utf-8")
    assert "workflow_dispatch" in text
    assert "schedule:" not in text
    assert "cron:" not in text
    assert "docs_flush.py flush" in text
    assert "agent/nightly-development" in text
    assert "git rev-list --count" not in text
    assert "ahead -ne 1" not in text
    policy = (REPO / "tools" / "docs_buffer_policy.py").read_text(encoding="utf-8")
    assert "BUFFER_FLUSH_SUBJECT_PREFIX" in policy
    assert "DAILY_FLUSH_SUBJECT_PREFIX" not in policy
