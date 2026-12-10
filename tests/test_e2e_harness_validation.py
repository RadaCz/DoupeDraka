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


def test_mara_regression_phase_not_on_e2e_smoke():
    """Regression must not schedule ignored dedicated specs on e2e-smoke (No tests found)."""
    harness = (FRONTEND / "e2e/e2e-harness-config.mjs").read_text(encoding="utf-8")
    assert "dedicatedSpecPhase(DEDICATED_SPECS.openIntentMaraUi" in harness
    assert "--project=e2e-smoke', DEDICATED_SPECS.openIntentMaraUi" not in harness


def test_playwright_e2e_dedicated_project_wired():
    pw = (FRONTEND / "e2e/playwright.config.ts").read_text(encoding="utf-8")
    assert "name: 'e2e-dedicated'" in pw
    assert "PLAYWRIGHT_E2E_DEDICATED_TEST_MATCH" in pw