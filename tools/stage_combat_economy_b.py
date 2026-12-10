"""Stage combatEconomy.ts for commit B (shouldOfferEndTurn only)."""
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


def apply_b_only(text: str) -> str:
    old = (
        "export function shouldOfferEndTurn(character: Character): boolean {\n"
        "  if (!character.in_combat || character.combat_turn === 'enemy') return false;\n"
        "  const actionUsed = flag(character, 'action_used');\n"
        "  const bonusUsed = flag(character, 'bonus_action_used');\n"
        "  if (!actionUsed && !bonusUsed) return false;\n"
        "  return !(actionUsed && bonusUsed);\n"
        "}"
    )
    new = (
        "export function shouldOfferEndTurn(character: Character): boolean {\n"
        "  if (!character.in_combat || character.combat_turn === 'enemy') return false;\n"
        "  const actionUsed = flag(character, 'action_used');\n"
        "  const bonusUsed = flag(character, 'bonus_action_used');\n"
        "  return actionUsed || bonusUsed;\n"
        "}"
    )
    if old not in text:
        raise SystemExit("expected shouldOfferEndTurn block not found in HEAD")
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
    stage_blob(apply_b_only(git_show_head()))
    print(f"staged {FILE} (commit B slice)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
