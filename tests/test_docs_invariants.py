"""Docs registry invariants — machine-checkable coherence (not prose review)."""

import json
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
CI_WORKFLOW = REPO / ".github" / "workflows" / "ci.yml"
EXECUTION_SEQUENCE = REPO / "docs" / "EXECUTION_SEQUENCE.md"
STATE = REPO / "docs" / "NIGHTLY_DEVELOPMENT_STATE.md"
QUEUE_DOD = REPO / "docs" / "queue-dod-contracts.json"
QUALITY_GATE_16 = REPO / "docs" / "quality-gate-16-spine.json"

KEY_DOC_PATHS = (
    "design/GDD.md",
    "AGENTS.md",
    "docs/NORTH_STAR.md",
    "docs/EXECUTION_SEQUENCE.md",
    "docs/NIGHTLY_DEVELOPMENT_STATE.md",
    "docs/MERGED_WORK_QUEUE.md",
    "docs/DOC_TRUTH_MAP.md",
    "docs/HANDOFF_TEMPLATE.md",
    "docs/agent-skills/post-action-verification.md",
)

HANDOFF_REQUIRED_HEADINGS = (
    "### Assumptions made",
    "### What was tried and rejected",
    "### What was decided",
    "### Why",
    "### What is done (with commit SHAs)",
    "### What is open / blocked",
    "### Single next step recommended",
)

MARKDOWN_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def test_key_startup_docs_exist():
    missing = [p for p in KEY_DOC_PATHS if not (REPO / p).is_file()]
    assert not missing, f"Missing startup docs: {missing}"


def test_handoff_template_has_seven_mandatory_sections():
    text = (REPO / "docs" / "HANDOFF_TEMPLATE.md").read_text(encoding="utf-8")
    missing = [h for h in HANDOFF_REQUIRED_HEADINGS if h not in text]
    assert not missing, f"HANDOFF_TEMPLATE.md missing headings: {missing}"


def test_handoff_template_includes_parent_coordinator_scope():
    text = (REPO / "docs" / "HANDOFF_TEMPLATE.md").read_text(encoding="utf-8")
    rule = (REPO / ".cursor" / "rules" / "coordinator-handoff.mdc").read_text(encoding="utf-8")
    assert "## Scope (who must emit)" in text
    assert "Parent / coordinator / voice root session" in text
    assert "Player experience development coordinator" in rule
    assert "alwaysApply: true" in rule


def test_agent_contract_router_is_always_apply():
    router = (REPO / ".cursor" / "rules" / "agent-contract-router.mdc").read_text(encoding="utf-8")
    agents = (REPO / "AGENTS.md").read_text(encoding="utf-8")
    assert "alwaysApply: true" in router
    assert "AGENT_CONTRACT.md" in router
    assert "Authority hierarchy" in agents
    assert "Operating contract (mandatory" not in agents


def test_doc_truth_map_internal_links_resolve():
    doc_truth = REPO / "docs" / "DOC_TRUTH_MAP.md"
    text = doc_truth.read_text(encoding="utf-8")
    broken: list[str] = []
    for match in MARKDOWN_LINK_RE.finditer(text):
        target = match.group(1)
        if target.startswith("http://") or target.startswith("https://") or target.startswith("#"):
            continue
        if target.startswith("../"):
            resolved = (doc_truth.parent / target).resolve()
        else:
            resolved = (doc_truth.parent / target).resolve()
        if not resolved.is_file():
            broken.append(target)
    assert not broken, f"DOC_TRUTH_MAP broken links: {broken[:12]}"


def test_execution_sequence_head_matches_state_pointer():
    seq = EXECUTION_SEQUENCE.read_text(encoding="utf-8")
    state = STATE.read_text(encoding="utf-8")
    head_match = re.search(
        r"## 4\. Aktuální krok\s+###\s+(.+)",
        seq,
        re.MULTILINE,
    )
    assert head_match, "EXECUTION_SEQUENCE §4 must name current step"
    head_title = head_match.group(1).strip()
    lowered = head_title.lower()
    row_ref = re.search(r"řádek \*\*(\d+)\*\*", head_title, re.IGNORECASE)
    legacy_srd_backbone = ("tranche" in lowered, "srd" in lowered, "backbone" in lowered)
    post_backbone_keywords = (
        "billing",
        "assembly",
        "narrator",
        "mobil",
        "webview",
        "interim",
        "guidance",
        "combat loop",
        "feed pacing",
        "explore die",
        "bell warden",
    )
    on_execution_sequence_row = row_ref is not None and int(row_ref.group(1)) >= 14
    assert (
        any(legacy_srd_backbone)
        or any(k in lowered for k in post_backbone_keywords)
        or on_execution_sequence_row
    ), head_title
    assert "EXECUTION_SEQUENCE" in state
    assert (
        "Aktuální krok" in state
        or "tranche 5" in state.lower()
        or "backbone" in state.lower()
        or "billing" in state.lower()
        or "MERGED 6" in state
    )


def test_quality_gate_16_ci_labels_in_ci_yml():
    payload = json.loads(QUALITY_GATE_16.read_text(encoding="utf-8"))
    spine = payload["primary_spine"]
    ci_src = CI_WORKFLOW.read_text(encoding="utf-8")
    assert spine["ci_job_name"] in ci_src or spine["ci_matrix_label"] in ci_src


def test_queue_dod_ci_gate_jobs_reference_ci_yml():
    payload = json.loads(QUEUE_DOD.read_text(encoding="utf-8"))
    ci_src = CI_WORKFLOW.read_text(encoding="utf-8").lower()
    aliases = {
        "backend + e2e (critical journeys)": ["backend", "critical"],
        "backend + e2e (journey spine)": ["backend", "journey spine"],
        "backend + e2e (journey cleric or wizard)": ["backend", "journey"],
        "e2e (journey *)": ["e2e"],
        "e2e (responsive layout) + frontend": ["responsive", "frontend"],
        "frontend": ["frontend"],
        "backend": ["backend:"],
    }
    for item_id, row in payload["items"].items():
        job = (row.get("ci_gate") or {}).get("job", "n/a")
        if job in ("n/a", "n/a (human)"):
            continue
        tokens = aliases.get(job, [t.strip().lower() for t in job.replace("+", " ").split() if t.strip()])
        assert any(tok in ci_src for tok in tokens), (
            f"queue-dod item {item_id} ci_gate.job {job!r} not reflected in ci.yml"
        )