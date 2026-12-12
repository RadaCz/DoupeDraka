"""Coordinator Task spawn JSON guard — tools/validate_coordinator_task.py."""

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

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