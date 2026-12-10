"""First cellar beat: class approaches open the panel without a prior generic inspect."""

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.models import CharacterState
from app.engine.service import GameEngine


def test_fresh_classes_see_preferred_panel_approach_first():
    game = GameEngine()
    cases = {
        "fighter": "cellar.panel_force",
        "rogue": "cellar.panel_thieves_tools",
        "wizard": "cellar.panel_mage_hand",
        "cleric": "cellar.panel_guidance",
    }
    for klass, preferred in cases.items():
        hero = game.create_character(20 + hash(klass) % 70, klass[:4], "human", klass)
        ids = [ix["interaction_id"] for ix in build_scene_package(hero)["interactions"]]
        assert preferred in ids
        # Preferred class approach appears before optional inspect.
        assert ids.index(preferred) < ids.index("cellar.inspect_panel")


def test_force_open_without_prior_inspect_marks_and_opens(monkeypatch):
    game = GameEngine()
    hero = game.create_character(1, "Force", "human", "fighter")
    assert not hero.quest_flags.get("cellar_panel_marked")
    assert "cellar.panel_force" in {
        ix["interaction_id"] for ix in build_scene_package(hero)["interactions"]
    }

    def _ok(_character, skill, dc, **kwargs):
        return game.roll("1d20", 20), True, ""

    monkeypatch.setattr(game, "skill_check", _ok)
    result, _ = game.resolve_action(hero, "force open the stone panel", None)
    assert result.state_changed
    assert hero.quest_flags.get("cellar_panel_marked")
    assert hero.quest_flags.get("cellar_panel_opened")


def test_class_first_beat_chips_survive_reload():
    game = GameEngine()
    hero = game.create_character(2, "Wiz", "human", "wizard")
    restored = CharacterState(**decode_character_state(encode_character_state(asdict(hero))))
    restored.location = "The Whispering Cellar"
    ids = {ix["interaction_id"] for ix in build_scene_package(restored)["interactions"]}
    assert "cellar.panel_mage_hand" in ids
    assert "cellar.inspect_panel" in ids
