"""Stage combatEconomy.ts for commit G (BONUS_ACTION_SPELLS only, after B committed)."""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILE = "frontend/src/combat/combatEconomy.ts"


def git_show_head() -> str:
    data = subprocess.check_output(["git", "show", f"HEAD:{FILE}"], cwd=ROOT)
    return data.decode("utf-8")


def apply_g_only(text: str) -> str:
    old = "export const BONUS_ACTION_SPELLS = new Set(['Healing Word']);"
    new = "export const BONUS_ACTION_SPELLS = new Set(['Healing Word', 'Shield of Faith', 'Misty Step']);"
    if old not in text:
        raise SystemExit("expected BONUS_ACTION_SPELLS line not found in HEAD")
    return text.replace(old, new, 1)


def stage_blob(content: str) -> None:
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n", delete=False) as f:
        f.write(content)
        path = f.name
    oid = subprocess.check_output(["git", "hash-object", "-w", path], cwd=ROOT, text=True).strip()
    subprocess.check_call(
        ["git", "update-index", "--cacheinfo", f"100644,{oid},{FILE}"],
        cwd=ROOT,
    )


def main() -> int:
    stage_blob(apply_g_only(git_show_head()))
    print(f"staged {FILE} (commit G slice)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
