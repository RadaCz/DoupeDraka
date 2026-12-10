from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(r"D:/DoupeDraka/frontend/e2e")
INCOMPLETE = re.compile(
    r"continue adventure\s*\|\s*pokra[cč]ovat",
    re.IGNORECASE,
)
SOLE_ACTION = re.compile(
    r"""locator\(\s*['\"]\[data-action=["']continue-adventure["']\]['\"]\s*\)"""
)
SOLE_ACTION_LOOSE = re.compile(
    r"""\[['"]data-action=["']continue-adventure["']\]"""
)

for path in sorted(ROOT.glob("*.spec.ts")):
    text = path.read_text(encoding="utf-8")
    issues: list[str] = []
    if INCOMPLETE.search(text):
        if "return to the fight" not in text.lower() and "OVERVIEW_RESUME" not in text:
            issues.append("incomplete-continue-label")
    for i, line in enumerate(text.splitlines(), 1):
        if "data-action=\"continue-adventure\"" in line or "data-action='continue-adventure'" in line:
            if "return-to-fight" not in line and "OVERVIEW_RESUME" not in line:
                issues.append(f"sole-continue-action:{i}")
        if INCOMPLETE.search(line) and "return to the fight" not in line.lower():
            issues.append(f"incomplete-label-line:{i}")
    if issues:
        print(f"{path.name}: {', '.join(issues[:12])}")
