"""Queue item 12: billing settlement stays on the Postgres fast-layer job.

v006 is event resolution JSON. Receipt settlement shipped as its successor v007.
The Postgres job runs `pytest -m "not slow"`, which collects this module's sibling
`test_sprint37_4_billing_settlement.py` (marker integration, not slow).
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CI = ROOT / ".github" / "workflows" / "ci.yml"
BILLING_TEST = ROOT / "tests" / "test_sprint37_4_billing_settlement.py"
V007 = ROOT / "alembic" / "versions" / "v007_receipt_billing_settlement.py"


def test_backend_postgres_job_runs_fast_layer_including_billing_settlement():
    workflow = CI.read_text(encoding="utf-8")
    match = re.search(r"\n  backend-postgres:.*?(?=\n  [a-z0-9-]+:|\Z)", workflow, re.S)
    assert match, "backend-postgres job missing"
    job = match.group(0)
    assert 'DOUPE_LIVE_HTTP: "1"' in job
    assert 'pytest -q -m "not slow"' in job
    assert "alembic upgrade head" in job
    assert "Billing settlement 37.4 (Postgres)" in job
    assert "test_sprint37_4_billing_settlement.py" in job

    billing = BILLING_TEST.read_text(encoding="utf-8")
    assert "pytest.mark.slow" not in billing
    assert "pytestmark = pytest.mark.integration" in billing
    assert "test_normal_short_rest_debits_once_with_ledger_ref" in billing
    assert "test_held_receipt_recovery_refunds_once" in billing

    migration = V007.read_text(encoding="utf-8")
    assert 'revision = "v007"' in migration
    assert 'down_revision = "v006"' in migration
    assert "billing_status" in migration
    assert "ledger_ref" in migration
