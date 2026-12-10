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


def test_stages_backend_surface_detects_alembic_and_api():
    g = _load_gates()
    assert g.stages_backend_surface(["alembic/versions/v007_foo.py"])
    assert g.stages_backend_surface(["app/api.py"])
    assert not g.stages_backend_surface(["app/engine/service.py"])


def test_verify_alembic_revision_uniqueness_passes_on_tip():
    g = _load_gates()
    assert g.verify_alembic_revision_uniqueness() == []