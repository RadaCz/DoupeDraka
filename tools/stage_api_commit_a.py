"""Stage app/api.py for commit A (E2E RNG only) without touching working-tree billing hunks."""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
API = ROOT / "app" / "api.py"


def git_show_head_api() -> str:
    data = subprocess.check_output(["git", "show", "HEAD:app/api.py"], cwd=ROOT)
    return data.decode("utf-8")


def apply_e2e_only(text: str) -> str:
    old_import = "from .e2e_rng import parse_e2e_rng_base"
    new_import = "from .e2e_rng import build_e2e_rng_identity, parse_e2e_rng_base"
    if old_import not in text:
        raise SystemExit(f"missing expected import line in HEAD api.py")
    text = text.replace(old_import, new_import, 1)
    old_bind = "            bind_engine_rng(character, game, _e2e_rng_base)\n            result, monster = game.resolve_action(character, text, active_monster)"
    new_bind = (
        "            e2e_identity = (\n"
        "                build_e2e_rng_identity(user.telegram_id, character.name)\n"
        "                if _e2e_rng_base is not None\n"
        "                else None\n"
        "            )\n"
        "            bind_engine_rng(character, game, _e2e_rng_base, e2e_identity)\n"
        "            result, monster = game.resolve_action(character, text, active_monster)"
    )
    if old_bind not in text:
        raise SystemExit("missing bind_engine_rng block in HEAD api.py")
    return text.replace(old_bind, new_bind, 1)


def strip_bom_worktree() -> bool:
    raw = API.read_bytes()
    if not raw.startswith(b"\xef\xbb\xbf"):
        return False
    API.write_bytes(raw[3:])
    return True


def stage_blob(content: str) -> None:
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="\n", delete=False, suffix=".py") as f:
        f.write(content)
        path = f.name
    oid = subprocess.check_output(["git", "hash-object", "-w", path], cwd=ROOT, text=True).strip()
    subprocess.check_call(
        ["git", "update-index", "--cacheinfo", f"100644,{oid},app/api.py"],
        cwd=ROOT,
    )


def main() -> int:
    if strip_bom_worktree():
        print("stripped UTF-8 BOM from app/api.py")
    staged = apply_e2e_only(git_show_head_api())
    stage_blob(staged)
    print("staged app/api.py (commit A slice)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
