"""Stage only Sprint 39.1 onOpenQuests hunk in App.tsx (keep maxLevel WIP unstaged in index)."""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REL = "frontend/src/App.tsx"


def main() -> int:
    text = subprocess.check_output(["git", "show", f"HEAD:{REL}"], cwd=ROOT).decode("utf-8")
    old = (
        "            onOpenSettings={() => navigate('settings')}\n"
        "            onRetryError={"
    )
    new = (
        "            onOpenSettings={() => navigate('settings')}\n"
        "            onOpenQuests={() => navigate('quests')}\n"
        "            onRetryError={"
    )
    if old not in text:
        raise SystemExit("onOpenQuests anchor not found in HEAD App.tsx")
    staged = text.replace(old, new, 1)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n", delete=False) as f:
        f.write(staged)
        path = f.name
    oid = subprocess.check_output(["git", "hash-object", "-w", path], cwd=ROOT, text=True).strip()
    subprocess.check_call(
        ["git", "update-index", "--cacheinfo", f"100644,{oid},{REL}"],
        cwd=ROOT,
    )
    print(f"staged index slice: {REL} (+onOpenQuests only)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
