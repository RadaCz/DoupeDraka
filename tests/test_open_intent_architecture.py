"""Open Intent architecture — allowlist matches director hook modules."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
DIRECTOR = REPO / "app" / "director"


def _load_gates():
    spec = importlib.util.spec_from_file_location(
        "agent_gates", REPO / "tools" / "agent_gates.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def _load_open_intent_engine():
    spec = importlib.util.spec_from_file_location(
        "open_intent_engine", DIRECTOR / "open_intent_engine.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def test_open_intent_allowlist_matches_director_hook_files():
    engine = _load_open_intent_engine()
    on_disk = {
        p.name
        for p in DIRECTOR.glob("*_open_intent.py")
        if p.is_file()
    }
    allow = set(engine.OPEN_INTENT_HOOK_ALLOWLIST)
    assert on_disk == allow, f"allowlist mismatch: extra={on_disk - allow} missing={allow - on_disk}"


def test_open_intent_architecture_gate_passes_on_tip():
    g = _load_gates()
    errors = g.verify_open_intent_hook_allowlist()
    assert errors == []


def test_open_intent_architecture_gate_cmd_exits_zero():
    import argparse

    g = _load_gates()
    assert g.cmd_open_intent_architecture(argparse.Namespace()) == 0


def test_open_intent_central_dispatch_imports():
    from app.director import open_intent as mod

    assert len(mod.OPEN_INTENT_HOOKS_BEFORE_ENGINE_INTENT) == 3
    assert len(mod.OPEN_INTENT_HOOKS_AFTER_ENGINE_INTENT) == 5