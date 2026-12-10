"""CI gate: forbid brittle Overview resume selectors in e2e specs.

Repeat CI failure class (#717 extended hang + regression): specs clicked or
asserted a single Continue adventure label / data-action while Overview had
already swapped to Return to the fight after mid-combat reload.

Specs must use the shared helpers / constants in
``frontend/e2e/chapter-one-complete-ui-helpers.ts``:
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
    helpers = (E2E_DIR / "chapter-one-complete-ui-helpers.ts").read_text(encoding="utf-8")
    for token in (
        "OVERVIEW_RESUME_ACTION",
        "OVERVIEW_RESUME_NAME",
        "clickOverviewResume",
        "tryClickOverviewResume",
        "return-to-fight",
        "continue-to-revive",
        "Return to the fight",
        "Vrátit se do boje",
    ):
        assert token in helpers, f"missing durable resume token in helpers: {token}"
