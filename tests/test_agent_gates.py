"""Mechanical agent-skill gates — clean-commit classifier."""

import importlib.util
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