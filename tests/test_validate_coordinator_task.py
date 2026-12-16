"""Coordinator Task spawn JSON guard — tools/validate_coordinator_task.py."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
VALIDATOR = REPO / "tools" / "validate_coordinator_task.py"


def _load():
    spec = importlib.util.spec_from_file_location("validate_coordinator_task", VALIDATOR)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def _good_payload() -> dict:
    return {
        "namespace": "cursor",
        "toolName": "Task",
        "arguments": {
            "description": "Quick repo probe",
            "prompt": "Grep for foo in app/ and report paths only.",
            "subagent_type": "explore",
            "model": "composer-2.5",
        },
    }


def test_validate_good_envelope():
    v = _load()
    assert v.validate_payload(_good_payload()) == []


def test_validate_rejects_bare_arguments_without_envelope():
    v = _load()
    bare = _good_payload()["arguments"]
    errs = v.validate_payload(bare)
    assert any("bare Task arguments" in e for e in errs)


def test_validate_allow_bare_legacy():
    v = _load()
    bare = _good_payload()["arguments"]
    assert v.validate_payload(bare, allow_bare=True) == []


def test_validate_misplaced_prompt_on_envelope():
    v = _load()
    bad = {
        "namespace": "cursor",
        "toolName": "Task",
        "description": "Bad",
        "prompt": "on envelope",
        "subagent_type": "explore",
        "model": "composer-2.5",
        "arguments": {},
    }
    errs = v.validate_payload(bad)
    assert any("envelope" in e.lower() and "arguments" in e.lower() for e in errs)


def test_validate_missing_prompt():
    v = _load()
    bad = _good_payload()
    del bad["arguments"]["prompt"]
    errs = v.validate_payload(bad)
    assert any("prompt" in e for e in errs)


def test_validate_empty_arguments():
    v = _load()
    errs = v.validate_payload(
        {"namespace": "cursor", "toolName": "Task", "arguments": {}}
    )
    assert any("empty" in e.lower() or "description" in e for e in errs)


def test_cli_rejects_bad_stdin():
    proc = subprocess.run(
        [sys.executable, str(VALIDATOR), "-"],
        input=json.dumps({"namespace": "cursor", "toolName": "Task", "arguments": {}}),
        capture_output=True,
        text=True,
        cwd=REPO,
    )
    assert proc.returncode != 0
    assert "FAILED" in proc.stderr or "prompt" in proc.stderr.lower()


def test_cli_accepts_good_stdin():
    proc = subprocess.run(
        [sys.executable, str(VALIDATOR), "-"],
        input=json.dumps(_good_payload()),
        capture_output=True,
        text=True,
        cwd=REPO,
    )
    assert proc.returncode == 0
    assert "OK" in proc.stdout


def test_validate_multiline_prompt_with_quotes():
    v = _load()
    payload = json.loads(
        (REPO / "tests/fixtures/coordinator-task/multiline-quotes-newlines.json").read_text(
            encoding="utf-8"
        )
    )
    assert v.validate_payload(payload) == []
    prompt = payload["arguments"]["prompt"]
    assert "\n" in prompt
    assert '"double quotes"' in prompt


def test_validate_file_prompt_ref_fixture():
    v = _load()
    path = REPO / "tests/fixtures/coordinator-task/file-prompt-ref.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    assert v.validate_payload(payload, repo_root=REPO) == []


def test_spawn_builder_round_trip():
    spec = importlib.util.spec_from_file_location(
        "coordinator_task_spawn", REPO / "tools/coordinator_task_spawn.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    args = mod.build_task_arguments(
        "Probe",
        'line\nwith "quotes"',
        "explore",
        "composer-2.5",
        run_in_background=False,
    )
    envelope = mod.build_call_dynamic_tool_payload(args)
    v = _load()
    assert v.validate_payload(envelope) == []


@pytest.mark.parametrize(
    "fixture_name,expect_ok",
    [
        ("good.json", True),
        ("multiline-quotes-newlines.json", True),
        ("file-prompt-ref.json", True),
        ("negative/missing-prompt.json", False),
        ("negative/empty-arguments.json", False),
        ("negative/misplaced-prompt-on-envelope.json", False),
        ("negative/prompt-null.json", False),
        ("negative/prompt-empty-string.json", False),
        ("negative/wrong-namespace.json", False),
        ("negative/run-in-background-string.json", False),
    ],
)
def test_coordinator_fixture_golden_json(fixture_name, expect_ok):
    path = REPO / "tests" / "fixtures" / "coordinator-task" / fixture_name
    assert path.is_file(), f"missing golden fixture {path}"
    proc = subprocess.run(
        [sys.executable, str(VALIDATOR), str(path)],
        capture_output=True,
        text=True,
        cwd=REPO,
    )
    if expect_ok:
        assert proc.returncode == 0, proc.stderr
    else:
        assert proc.returncode != 0


def test_good_fixture_matches_validator_inline_shape():
    v = _load()
    fixture = json.loads(
        (REPO / "tests/fixtures/coordinator-task/good.json").read_text(encoding="utf-8")
    )
    assert v.validate_payload(fixture) == []
    inline = _good_payload()
    assert inline == fixture