"""Frontend must not duplicate engine Nib bell social action selection."""

from __future__ import annotations

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
GAME_ACTIONS = REPO / "frontend" / "src" / "game" / "gameActions.ts"
NIB_SCENE = REPO / "frontend" / "src" / "game" / "nibTalkFromScene.ts"


def test_game_actions_has_no_nib_bell_social_decision_tree():
    text = GAME_ACTIONS.read_text(encoding="utf-8")
    assert "preferredNibBellSocialAction" not in text
    for flag in (
        "nib_bell_persuasion_failed",
        "nib_bell_deception_used",
        "nib_bell_intimidation_used",
        "nib_ledger_bargain_resolved",
    ):
        assert flag not in text, f"{flag} must stay server-side only"


def test_nib_talk_from_scene_reads_scene_package_only():
    text = NIB_SCENE.read_text(encoding="utf-8")
    assert "talk_action_hint" in text
    assert "quest_flags" not in text
    assert "nib_bell_" not in text
    assert "skill_proficiencies" not in text