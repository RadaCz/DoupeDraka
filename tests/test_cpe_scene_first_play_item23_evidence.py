"""Master queue item 23 — scene-first Play UI evidence at 320–430 px."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
REGISTRY = REPO / "docs" / "cpe-item-23-scene-first-play-evidence.json"


def _load_gates():
    spec = importlib.util.spec_from_file_location(
        "agent_gates", REPO / "tools" / "agent_gates.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def test_cpe_scene_first_play_item23_evidence_gate():
    import argparse

    g = _load_gates()
    assert g.cmd_cpe_scene_first_play_item23_evidence(argparse.Namespace()) == 0


def test_item23_registry_width_gate_documents_320_430():
    payload = json.loads(REGISTRY.read_text(encoding="utf-8"))
    assert payload.get("master_queue_item") == 23
    assert payload.get("width_gate_px") == [320, 430]
    proofs = payload.get("machine_proofs") or []
    assert len(proofs) >= 4