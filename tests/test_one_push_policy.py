"""Bounded push-pair policy tests + CI wiring contract."""

from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
CI_GATE_WORKFLOW = REPO / ".github" / "workflows" / "ci.yml"

POLICY_PATH = REPO / "tools" / "one_push_policy.py"
GATES_PATH = REPO / "tools" / "agent_gates.py"

NULL = "0" * 40

_RECORDED_SRD7_BEFORE = "832c40d746de2f9b3cefdc48501dcf1235376a01"
_RECORDED_SRD7_AFTER = "8b1fb07655e0b9dbf7923b77ee2e1d6ad5ece1fb"
_RECORDED_SRD7_FIRST = "8b9eecc50219d201a74eab39de1a5db02e73767f"
_RECORDED_SRD7_SECOND = "8b1fb07655e0b9dbf7923b77ee2e1d6ad5ece1fb"
_RECORDED_SRD7_FIRST_SUBJECT = (
    "SRD tranche 7: skill pin layer, Ch1 DC hooks, and srd_skill_facts loader."
)
_RECORDED_SRD7_SECOND_SUBJECT = "docs-rules: record 8b9eecc on SRD tranche 7 closure row."


def _load_policy():
    spec = importlib.util.spec_from_file_location("one_push_policy", POLICY_PATH)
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


def test_should_enforce_only_nightly_branch():
    p = _load_policy()
    assert p.should_enforce_for_ref("refs/heads/agent/nightly-development")
    assert p.should_enforce_for_ref("agent/nightly-development")
    assert not p.should_enforce_for_ref("refs/heads/main")
    assert not p.should_enforce_for_ref(None)


def test_skips_null_before_sha():
    p = _load_policy()
    assert p.is_null_before(None)
    assert p.is_null_before("")
    assert p.is_null_before(NULL)
    err = p.check_one_push(
        ref="refs/heads/agent/nightly-development",
        before=NULL,
        after="a" * 40,
        rev_list_count=lambda _b, _a: 99,
    )
    assert err is None


def test_violation_when_more_than_two_commits():
    p = _load_policy()
    err = p.check_one_push(
        ref="refs/heads/agent/nightly-development",
        before="b" * 40,
        after="c" * 40,
        rev_list_count=lambda _b, _a: 3,
    )
    assert err is not None
    assert "3 commit" in err


def test_violation_when_two_commits_not_sanctioned():
    p = _load_policy()
    err = p.check_one_push(
        ref="refs/heads/agent/nightly-development",
        before="b" * 40,
        after="c" * 40,
        rev_list_count=lambda _b, _a: 2,
        rev_list=lambda _b, _a: ["a" * 40, "b" * 40],
        subject_for_sha=lambda sha: "harness-ci: partial" if sha.startswith("a") else "harness-ci: partial 2",
    )
    assert err is not None
    assert "sanctioned pair" in err


def test_allows_product_ui_then_harness_ci_as_one_slice_push():
    p = _load_policy()
    shas = ["a" * 40, "b" * 40]
    subjects = {
        shas[0]: "product-ui: wire location plates",
        shas[1]: "harness-ci: assert all plates load",
    }
    subject_for_sha = lambda sha: subjects[sha]

    err = p.check_one_push(
        ref="refs/heads/agent/nightly-development",
        before="c" * 40,
        after="d" * 40,
        rev_list_count=lambda _b, _a: 2,
        rev_list=lambda _b, _a: shas,
        subject_for_sha=subject_for_sha,
    )
    assert err is None
    assert p.check_local_commits_ahead(shas, subject_for_sha=subject_for_sha) is None


def test_rejects_harness_ci_then_product_ui_as_one_slice_push():
    p = _load_policy()
    shas = ["a" * 40, "b" * 40]
    subjects = {
        shas[0]: "harness-ci: assert all plates load",
        shas[1]: "product-ui: wire location plates",
    }
    err = p.check_one_push(
        ref="refs/heads/agent/nightly-development",
        before="c" * 40,
        after="d" * 40,
        rev_list_count=lambda _b, _a: 2,
        rev_list=lambda _b, _a: shas,
        subject_for_sha=lambda sha: subjects[sha],
    )
    assert err is not None
    assert "sanctioned pair" in err


def test_allows_single_commit_push():
    p = _load_policy()
    err = p.check_one_push(
        ref="refs/heads/agent/nightly-development",
        before="b" * 40,
        after="c" * 40,
        rev_list_count=lambda _b, _a: 1,
    )
    assert err is None


def test_recorded_srd_tranche7_two_commit_push_is_sanctioned():
    """Recorded CI push 832c40d..8b1fb07 (8b9eecc + 8b1fb07); no live git on shallow CI."""
    p = _load_policy()
    subjects = {
        _RECORDED_SRD7_FIRST: _RECORDED_SRD7_FIRST_SUBJECT,
        _RECORDED_SRD7_SECOND: _RECORDED_SRD7_SECOND_SUBJECT,
    }
    count = p.count_commits_in_push(
        _RECORDED_SRD7_BEFORE,
        _RECORDED_SRD7_AFTER,
        rev_list_count=lambda _b, _a: 2,
    )
    assert count == 2
    err = p.check_one_push(
        ref="refs/heads/agent/nightly-development",
        before=_RECORDED_SRD7_BEFORE,
        after=_RECORDED_SRD7_AFTER,
        rev_list_count=lambda _b, _a: 2,
        rev_list=lambda _b, _a: [_RECORDED_SRD7_FIRST, _RECORDED_SRD7_SECOND],
        subject_for_sha=lambda sha: subjects[sha],
    )
    assert err is None


def test_one_push_ci_subcommand_accepts_valid_range(monkeypatch):
    g = _load_gates()
    monkeypatch.setattr(
        g,
        "check_one_push",
        lambda **_: None,
    )
    ns = argparse.Namespace(before="a" * 40, after="b" * 40)
    assert g.cmd_one_push_ci(ns) == 0


def test_one_push_ci_subcommand_exits_on_violation(monkeypatch):
    g = _load_gates()
    monkeypatch.setattr(
        g,
        "check_one_push",
        lambda **_: "one-push GATE: simulated",
    )
    ns = argparse.Namespace(before="a" * 40, after="b" * 40)
    with pytest.raises(SystemExit):
        g.cmd_one_push_ci(ns)


def test_ci_gate_yml_declares_one_commit_per_push_job():
    text = CI_GATE_WORKFLOW.read_text(encoding="utf-8")
    assert "one-commit-per-push:" in text
    assert "one-push-ci" in text
    assert "github.event.before" in text
    assert "refs/heads/agent/nightly-development" in text
