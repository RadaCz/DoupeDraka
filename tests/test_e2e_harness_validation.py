"""E2E harness static contract — must pass before Playwright suite (see validate-e2e-harness.mjs)."""

import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FRONTEND = REPO / "frontend"


def test_e2e_harness_validation_script():
    proc = subprocess.run(
        ["node", "e2e/validate-e2e-harness.mjs"],
        cwd=FRONTEND,
        capture_output=True,
        text=True,
        check=False,
    )
    combined = (proc.stdout or "") + (proc.stderr or "")
    assert proc.returncode == 0, (
        "E2E harness validation failed — fix config/spec/runner mismatches before CI:\n"
        f"{combined}"
    )