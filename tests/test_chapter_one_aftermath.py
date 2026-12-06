"""Post–Bell Warden report-back: reason to continue after Chapter One."""

import random

from app.director.scene_package import build_scene_package
from app.engine.location_atmosphere import location_arrival_atmosphere
from app.engine.npc_interactions import FLAG_CALDUS_WARDEN_REPORT
from app.engine.service import GameEngine


def _shrine_after_victory():
    game = GameEngine(random.Random(11))
    hero = game.create_character(1, "Closer", "human", "fighter")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags = {
        "bell_quest_complete": True,
        "vault_unlocked": True,
        "vault_hint_given": True,
        "chapter_one_complete": True,
    }
    return game, hero


def test_caldus_no_longer_claims_warden_still_waits_after_victory():
    game, hero = _shrine_after_victory()
    result, _ = game.resolve_action(hero, "talk to Caldus about the Bell Warden", None)
    joined = " ".join(result.events).casefold()
    assert "still waits" not in joined
    assert hero.quest_flags[FLAG_CALDUS_WARDEN_REPORT]
    assert "deeper rhythm" in joined
    assert result.state_changed

    again, _ = game.resolve_action(hero, "talk to Caldus about the Bell Warden", None)
    assert not again.state_changed
    assert "already knows" in " ".join(again.events).casefold()


def test_boss_reward_points_player_to_caldus_report():
    game = GameEngine(random.Random(3))
    hero = game.create_character(1, "Boss", "human", "fighter")
    hero.level = 3
    hero.location = "The Bell Warden's Pit"
    hero.quest_flags["vault_unlocked"] = True
    lines = game._chapter_one_boss_rewards(hero, "bell_warden")
    assert hero.quest_flags["chapter_one_complete"]
    assert any("caldus" in line.casefold() for line in lines)
    assert any("warden" in line.casefold() for line in lines)


def test_shrine_chip_and_atmosphere_for_warden_report():
    _, hero = _shrine_after_victory()
    ids = {s["interaction_id"] for s in build_scene_package(hero)["ui_suggestions"]}
    assert "shrine.report_warden_victory" in ids
    # Ending beat must not be buried under unresolved altar moral chips.
    assert "shrine.altar_respect" not in ids
    assert "shrine.altar_take" not in ids
    atmosphere = location_arrival_atmosphere(hero)
    assert "waits to hear" in atmosphere.casefold()

    hero.quest_flags[FLAG_CALDUS_WARDEN_REPORT] = True
    ids_after = {s["interaction_id"] for s in build_scene_package(hero)["ui_suggestions"]}
    assert "shrine.report_warden_victory" not in ids_after
