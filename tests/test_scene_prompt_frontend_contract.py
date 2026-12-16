"""scenePrompt must prefer quest_context objective overlay — no quest flag trees."""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
GAME_ACTIONS = REPO / "frontend" / "src" / "game" / "gameActions.ts"


def test_scene_prompt_uses_quest_objective_source():
    text = GAME_ACTIONS.read_text(encoding="utf-8")
    block_start = text.index("export function scenePrompt")
    block = text[block_start:block_start + 2800]
    assert "questObjectiveSource" in block
    assert "bell_quest_accepted" not in block
    assert "vault_unlocked" not in block