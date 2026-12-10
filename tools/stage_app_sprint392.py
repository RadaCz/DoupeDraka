"""Stage Sprint 39.2 App.tsx in the index without the Character maxLevel WIP line."""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REL = "frontend/src/App.tsx"
MAX_LEVEL_LINE = "            maxLevel={catalog?.ruleset?.max_level ?? 3}\n"


def main() -> int:
    path = ROOT / REL
    text = path.read_text(encoding="utf-8")
    if MAX_LEVEL_LINE not in text:
        print(f"WARN: maxLevel line absent from working tree; staging full {REL}")
        staged = text
    else:
        staged = text.replace(MAX_LEVEL_LINE, "", 1)
        if MAX_LEVEL_LINE in staged:
            raise SystemExit("multiple maxLevel lines — abort")

    with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n", delete=False) as f:
        f.write(staged)
        tmp = f.name
    oid = subprocess.check_output(["git", "hash-object", "-w", tmp], cwd=ROOT, text=True).strip()
    subprocess.check_call(
        ["git", "update-index", "--cacheinfo", f"100644,{oid},{REL}"],
        cwd=ROOT,
    )
    print(f"staged index slice: {REL} (39.2 without maxLevel)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
