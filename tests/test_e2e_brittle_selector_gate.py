"""CI gate: forbid brittle Overview resume selectors in e2e specs.

Repeat CI failure class (#717 extended hang + regression): specs clicked or
asserted a single Continue adventure label / data-action while Overview had
already swapped to Return to the fight after mid-combat reload.

Specs must use the shared helpers / constants in
``frontend/e2e/lib/navigation.ts`` (re-exported by
``chapter-one-complete-ui-helpers.ts``):
``clickOverviewResume``, ``tryClickOverviewResume``,
``clickOverviewResumeOrEnter``, ``OVERVIEW_RESUME_ACTION``,
``OVERVIEW_RESUME_NAME``.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
E2E_DIR = REPO / "frontend" / "e2e"

# Incomplete bilingual Continue regexes that omit fight/revive synonyms.
_INCOMPLETE_CONTINUE_LABEL = re.compile(
    r"continue adventure\s*\|\s*pokra[cč]ovat",
    re.IGNORECASE,
)

# Sole continue-adventure data-action without the fight/revive siblings.
_SOLE_CONTINUE_ACTION = re.compile(
    r"""\[data-action=["']continue-adventure["']\]"""
)

def test_e2e_specs_use_shared_overview_resume_helpers():
    failures: list[str] = []
    for path in sorted(E2E_DIR.glob("*.spec.ts")):
        text = path.read_text(encoding="utf-8")
        for i, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            if not stripped or stripped.startswith("//") or stripped.startswith("*"):
                continue
            if _INCOMPLETE_CONTINUE_LABEL.search(line) and "return to the fight" not in line.lower():
                if "OVERVIEW_RESUME" not in line:
                    failures.append(f"{path.name}:{i}: incomplete Continue label regex — use OVERVIEW_RESUME_* / clickOverviewResume*")
            if _SOLE_CONTINUE_ACTION.search(line) and "return-to-fight" not in line:
                if "OVERVIEW_RESUME" not in line:
                    failures.append(
                        f"{path.name}:{i}: sole data-action=continue-adventure — use OVERVIEW_RESUME_ACTION / clickOverviewResume*"
                    )
    assert not failures, (
        "Brittle Overview resume selectors in e2e specs "
        "(mid-fight CTA is Return to the fight). Route through "
        "frontend/e2e/chapter-one-complete-ui-helpers.ts:\n  - "
        + "\n  - ".join(failures)
    )


def test_overview_resume_constants_cover_fight_and_revive_synonyms():
    labels = (E2E_DIR / "lib" / "labels.ts").read_text(encoding="utf-8")
    for token in (
        "OVERVIEW_RESUME_ACTION",
        "OVERVIEW_RESUME_NAME",
        "return-to-fight",
        "continue-to-revive",
        "Return to the fight",
        "Vrátit se do boje",
    ):
        assert token in labels, f"missing durable resume token in lib/labels.ts: {token}"
    helpers = (E2E_DIR / "chapter-one-complete-ui-helpers.ts").read_text(encoding="utf-8")
    assert "./lib/navigation.ts" in helpers
    for token in ("clickOverviewResume", "tryClickOverviewResume", "resumeAdventureAfterReload"):
        assert token in helpers, f"mega-helpers must re-export {token}"


_LIB_LAYERS = (
    "lib/timeouts.ts",
    "lib/labels.ts",
    "lib/navigation.ts",
    "lib/waits.ts",
    "lib/pending-turn.ts",
    "lib/mobile-layout.ts",
)

_SHARED_ONLY_SPECS = (
    "telegram-webview-resume.spec.ts",
    "playtest-4-action-retry.spec.ts",
)


def test_e2e_lib_layers_exist_and_resume_is_not_forked():
    for relative in _LIB_LAYERS:
        assert (E2E_DIR / relative).is_file(), relative
    definitions: list[str] = []
    for path in E2E_DIR.rglob("*.ts"):
        text = path.read_text(encoding="utf-8")
        if "export async function resumeAdventureAfterReload" in text:
            definitions.append(path.relative_to(E2E_DIR).as_posix())
    assert definitions == ["lib/navigation.ts"]


def test_resume_and_retry_specs_use_only_shared_lib_layers():
    for name in _SHARED_ONLY_SPECS:
        text = (E2E_DIR / name).read_text(encoding="utf-8")
        assert "chapter-one-complete-ui-helpers" not in text, name
        assert "mobile-helpers" not in text, name
        for layer in ("lib/labels.ts", "lib/navigation.ts", "lib/waits.ts", "lib/pending-turn.ts", "lib/mobile-layout.ts"):
            assert layer in text, f"{name} must import {layer}"


def test_regression_and_extended_matrix_include_continue_map_quests_nav():
    """Item 15 — each regression GHA shard + extended suite must schedule nav-proof specs."""
    import subprocess

    script = """
import { readFileSync } from 'node:fs';
import { SUITE_PHASES } from './e2e/e2e-harness-config.mjs';

const NAV_ASSERT = 'assertContinueMapQuestsNav';
const NAV_ANCHORS = new Set([
  'continue-map-quests-nav.spec.ts',
  'telegram-webview-resume.spec.ts',
  'combat-exploration-continuity.spec.ts',
  'player-journey-hub.spec.ts',
  'first-session.spec.ts',
]);

function specUsesNav(specBasename) {
  if (!NAV_ANCHORS.has(specBasename)) return false;
  return readFileSync('./e2e/' + specBasename, 'utf8').includes(NAV_ASSERT);
}

function specsInSuite(suite) {
  const out = new Set();
  for (const phase of SUITE_PHASES[suite]) {
    for (const arg of phase) {
      if (arg.includes('.spec.')) out.add(arg.replace(/^e2e\\//, ''));
    }
  }
  return out;
}

const failures = [];
for (const suite of ['regression-combat', 'regression-open-intent', 'regression-class-slices', 'regression-coupling-smoke', 'extended']) {
  const specs = specsInSuite(suite);
  const withNav = [...specs].filter(specUsesNav);
  if (withNav.length === 0) {
    failures.push(`${suite}: no spec with ${NAV_ASSERT} in phase list`);
  }
}
if (failures.length) {
  console.error(failures.join('\\n'));
  process.exit(1);
}
"""
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", script],
        cwd=REPO / "frontend",
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
