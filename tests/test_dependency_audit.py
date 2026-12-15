"""Queue item 13: allowlist filtering for the dependency audit script."""

from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "dependency_audit.py"
ALLOWLIST = ROOT / "scripts" / "dependency_audit_allowlist.txt"
CI = ROOT / ".github" / "workflows" / "ci.yml"


def _audit_module():
    spec = importlib.util.spec_from_file_location("dependency_audit", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_allowlist_file_exists_and_ci_runs_the_audit():
    assert ALLOWLIST.is_file()
    workflow = CI.read_text(encoding="utf-8")
    assert "python scripts/dependency_audit.py" in workflow
    module = _audit_module()
    assert [path.name for path in module.REQUIREMENTS] == [
        "requirements.lock",
        "requirements-dev.lock",
    ]


def test_unallowlisted_findings_keep_unknown_ids_and_drop_aliases():
    module = _audit_module()
    report = [
        {
            "name": "example",
            "version": "1.0.0",
            "vulns": [
                {"id": "PYSEC-2099-1", "aliases": ["CVE-2099-1"]},
                {"id": "PYSEC-2099-2", "aliases": ["CVE-2099-2"]},
            ],
        }
    ]
    assert module.unallowlisted(report, {"CVE-2099-1"}) == ["example==1.0.0 PYSEC-2099-2"]
    assert module.unallowlisted(report, {"package:example"}) == []
    assert module.unallowlisted(report, set()) == [
        "example==1.0.0 PYSEC-2099-1",
        "example==1.0.0 PYSEC-2099-2",
    ]


def test_allowlist_loader_skips_comments():
    module = _audit_module()
    allowed = module.load_allowlist()
    assert all(not item.startswith("#") for item in allowed)
