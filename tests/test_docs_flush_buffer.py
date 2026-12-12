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


def test_gate_rejects_off_window_with_exact_wait_string(monkeypatch):
    p = _load_policy()
    monkeypatch.setattr(p, "list_files_in_push", lambda _b, _a: ["docs/STATE.md"])
    monkeypatch.setattr(
        p,
        "list_commits_in_push",
        lambda _b, _a: ["c" * 40],
    )
    monkeypatch.setattr(p, "commit_subject", lambda _sha: "docs-rules: STATE snapshot")
    err = p.check_docs_buffer_push_gate(
        ref="refs/heads/agent/nightly-development",
        before="b" * 40,
        after="c" * 40,
        allow_bypass=False,
    )
    assert err is not None
    assert p.WAIT_FOR_DAILY_FLUSH in err


def test_gate_allows_daily_flush_subject(monkeypatch):
    p = _load_policy()
    monkeypatch.setattr(p, "list_files_in_push", lambda _b, _a: ["docs/STATE.md"])
    monkeypatch.setattr(p, "list_commits_in_push", lambda _b, _a: ["c" * 40])
    monkeypatch.setattr(
        p,
        "commit_subject",
        lambda _sha: "docs-rules: daily docs flush (2025-12-12 UTC)",
    )
    err = p.check_docs_buffer_push_gate(
        ref="refs/heads/agent/nightly-development",
        before="b" * 40,
        after="c" * 40,
        allow_bypass=False,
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
        allow_bypass=False,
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
        lambda **_: "docs-buffer GATE: wait for daily flush",
    )
    ns = argparse.Namespace(before="a" * 40, after="b" * 40)
    with pytest.raises(SystemExit):
        g.cmd_docs_buffer_ci(ns)


def test_ci_gate_yml_declares_docs_buffer_gate_job():
    text = CI_GATE_WORKFLOW.read_text(encoding="utf-8")
    assert "docs-buffer-gate:" in text
    assert "docs-buffer-ci" in text
    assert "docs_buffer_policy.py ci-classify" in text


def test_docs_daily_flush_workflow_exists():
    text = FLUSH_WORKFLOW.read_text(encoding="utf-8")
    assert "workflow_dispatch" in text
    assert "docs_flush.py flush" in text
    assert "agent/nightly-development" in text