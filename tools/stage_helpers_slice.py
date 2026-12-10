"""Stage chapter-one-e2e-helpers.ts slices for commits C or D."""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REL = "frontend/e2e/chapter-one-e2e-helpers.ts"


def git_show(ref: str) -> str:
    data = subprocess.check_output(["git", "show", f"{ref}:{REL}"], cwd=ROOT)
    return data.decode("utf-8")


def extract_block(text: str, start_pat: str) -> tuple[str, str, str]:
    """Return (before, block, after) starting at a line matching start_pat."""
    m = re.search(start_pat, text, re.MULTILINE)
    if not m:
        raise SystemExit(f"pattern not found: {start_pat}")
    start = m.start()
    rest = text[m.end() :]
    nxt = re.search(
        r"\n(?:export async function |export function |async function )",
        rest,
    )
    end = m.end() + (nxt.start() if nxt else len(rest))
    return text[:start], text[start:end], text[end:]


def replace_function(text: str, name: str, replacement: str) -> str:
    pat = rf"(export async function {re.escape(name)}\b[\s\S]*?)(?=\nexport async function |\nexport function |\nasync function |\Z)"
    if not re.search(pat, text):
        raise SystemExit(f"function {name} not found in target")
    repl = replacement.rstrip() + "\n"
    return re.sub(pat, repl, text, count=1)


def remove_function(text: str, name: str) -> str:
    pat = rf"\n?(export async function {re.escape(name)}\b[\s\S]*?)(?=\nexport async function |\nexport function |\nasync function |\Z)"
    return re.sub(pat, "\n", text, count=1)


def build_commit_c(working: str, head: str) -> str:
    out = working
    for fn in ("earnBanditEvidenceViaEngine", "earnChapterOneShopGold"):
        m = re.search(
            rf"export async function {fn}\b[\s\S]*?(?=\nexport async function |\nexport function |\nasync function |\Z)",
            head,
        )
        if not m:
            raise SystemExit(f"{fn} missing in HEAD")
        out = replace_function(out, fn, m.group(0))
    for fn in ("ghoulUiPlayerCombatTurn", "startGhoulCombatForUi"):
        out = remove_function(out, fn)
    return out


def build_commit_d(working: str) -> str:
    return working


def stage_blob(content: str) -> None:
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n", delete=False) as f:
        f.write(content)
        path = f.name
    oid = subprocess.check_output(["git", "hash-object", "-w", path], cwd=ROOT, text=True).strip()
    subprocess.check_call(
        ["git", "update-index", "--cacheinfo", f"100644,{oid},{REL}"],
        cwd=ROOT,
    )


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("slice", choices=("c", "d"))
    args = p.parse_args()
    working = Path(ROOT / REL).read_text(encoding="utf-8")
    head = git_show("HEAD")
    if args.slice == "c":
        content = build_commit_c(working, head)
    else:
        content = build_commit_d(working)
    stage_blob(content)
    print(f"staged {REL} (commit {args.slice.upper()} slice)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
