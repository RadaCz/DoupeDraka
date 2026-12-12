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


def test_regression_shards_cover_full_coupling_suite():
    harness = (FRONTEND / "e2e/e2e-harness-config.mjs").read_text(encoding="utf-8")
    assert "REGRESSION_COMBAT_PHASES" in harness
    assert "regression-coupling-smoke" in harness
    proc = __import__("subprocess").run(
        [
            "node",
            "--input-type=module",
            "-e",
            """
import {
  REGRESSION_PHASES,
  SUITE_PHASES,
} from './e2e/e2e-harness-config.mjs';
const shards = [
  ...SUITE_PHASES['regression-combat'],
  ...SUITE_PHASES['regression-open-intent'],
  ...SUITE_PHASES['regression-class-slices'],
  ...SUITE_PHASES['regression-coupling-smoke'],
];
// GHA shards each open with CONTINUE_MAP_QUESTS_NAV_PHASE; local REGRESSION_PHASES dedupes to one.
const expectedLocal = shards.length - 3;
if (REGRESSION_PHASES.length !== expectedLocal) {
  console.error('local regression phases', REGRESSION_PHASES.length, 'expected', expectedLocal, 'shards', shards.length);
  process.exit(1);
}
""",
        ],
        cwd=FRONTEND,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr


def test_playwright_e2e_dedicated_project_wired():
    pw = (FRONTEND / "e2e/playwright.config.ts").read_text(encoding="utf-8")
    assert "name: 'e2e-dedicated'" in pw
    assert "PLAYWRIGHT_E2E_DEDICATED_TEST_MATCH" in pw


def test_ci_e2e_matrix_dual_end_consumer():
    """Pytest consumer: CI_E2E_MATRIX_SUITES must match ci.yml matrix (source: validate-e2e-harness)."""
    proc = subprocess.run(
        ["node", "e2e/validate-e2e-harness.mjs", "--matrix-contract-json"],
        cwd=FRONTEND,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, (proc.stdout or "") + (proc.stderr or "")
    contract = __import__("json").loads(proc.stdout.strip().splitlines()[-1])
    assert contract["inSync"], contract