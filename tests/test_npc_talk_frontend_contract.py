"""Frontend must not duplicate engine NPC talk_action_hint selection (Caldus, Nib, Mara)."""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
GAME_ACTIONS = REPO / "frontend" / "src" / "game" / "gameActions.ts"
NPC_SCENE = REPO / "frontend" / "src" / "game" / "npcTalkFromScene.ts"


def test_game_actions_npc_talk_uses_scene_hint_only():
    text = GAME_ACTIONS.read_text(encoding="utf-8")
    assert "npcTalkActionHintFromScene" in text
    # Caldus/Mara shrine flag trees must not return under resolveNpcTalkAction.
    block_start = text.index("export function resolveNpcTalkAction")
    block_end = text.index("export { BELL_WARDEN_MIN_LEVEL")
    block = text[block_start:block_end]
    assert "bell_quest_accepted" not in block
    assert "bell_quest_complete" not in block
    assert "vault_hint_given" not in block


def test_npc_talk_from_scene_reads_scene_package_only():
    text = NPC_SCENE.read_text(encoding="utf-8")
    assert "talk_action_hint" in text
    assert "quest_flags" not in text
    assert "bell_quest_" not in text