"""After the Warden falls, the journey still points at Caldus — begin→end coda."""

from dataclasses import asdict

from app.db import decode_character_state, encode_character_state
from app.director.chapter_one_catalog import (
    build_available_interactions,
    build_quest_context,
)
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine


def _hero_after_warden(**extra):
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.quest_flags["chapter_one_complete"] = True
    hero.quest_flags.update(extra)
    return game, hero


def test_quest_context_keeps_caldus_report_after_warden():
    _game, hero = _hero_after_warden()
    hero.location = "The Bell Warden's Pit"
    ctx = build_quest_context(hero)
    assert ctx.get("main_quest_step_id") == "caldus_warden_victory_reported"


def test_quest_context_opens_green_hand_after_report():
    _game, hero = _hero_after_warden(caldus_warden_victory_reported=True)
    ctx = build_quest_context(hero)
    assert ctx.get("main_quest_step_id") == "green_hand_quest_accepted"


def test_non_shrine_offers_coda_travel_chip():
    _game, hero = _hero_after_warden()
    hero.location = "The Vault of Echoes"
    ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "coda.return_report_caldus" in ids


def test_coda_travel_hidden_after_echo_or_silt_heart_continuation():
    from app.engine.river_brass_scavenge import FLAG_RIVER_COMPLETE, FLAG_RIVER_KNOWN

    _game, hero = _hero_after_warden(
        green_hand_campaign_complete=True,
        echo_ward_complete=True,
        silt_heart_echo_settled=True,
    )
    hero.quest_flags[FLAG_RIVER_KNOWN] = True
    hero.quest_flags[FLAG_RIVER_COMPLETE] = True
    hero.location = "The Underground River"
    ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "coda.return_report_caldus" not in ids
    assert "river.travel_shrine_after_pulse" in ids


def test_pit_coda_travel_uses_first_hop_not_direct_shrine():
    game, hero = _hero_after_warden()
    hero.quest_flags["vault_unlocked"] = True
    hero.location = "The Bell Warden's Pit"
    by_id = {ix["interaction_id"]: ix for ix in build_available_interactions(hero)}
    coda = by_id["coda.return_report_caldus"]
    assert coda["suggested_action_text"] == "travel to The Vault of Echoes"
    result, _ = game.resolve_action(hero, coda["suggested_action_text"], None)
    assert result.state_changed
    assert hero.location == "The Vault of Echoes"


def test_shrine_offers_report_chip_not_coda_travel():
    _game, hero = _hero_after_warden()
    hero.location = "The Shrine of the Forgotten"
    ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "shrine.report_warden_victory" in ids
    assert "coda.return_report_caldus" not in ids


def test_scene_package_carries_coda_step_id():
    _game, hero = _hero_after_warden()
    hero.location = "The Sunken Corridor"
    pkg = build_scene_package(hero)
    assert pkg["quest_context"]["main_quest_step_id"] == "caldus_warden_victory_reported"


def test_under_level_offers_crypt_and_camp_xp_travel():
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.level = 2
    hero.quest_flags["vault_unlocked"] = True
    hero.location = "The Vault of Echoes"
    ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "prep.seek_crypt_relic_power" in ids
    # Bandit Camp is not adjacent to the Vault — first hop is the shrine road.
    assert "prep.seek_bandit_camp_via_route" in ids


def test_level_3_hides_xp_prep_travel():
    game = GameEngine()
    hero = game.create_character(1, "Hero", "human", "fighter")
    hero.level = 3
    hero.quest_flags["vault_unlocked"] = True
    hero.location = "The Vault of Echoes"
    ids = {ix["interaction_id"] for ix in build_available_interactions(hero)}
    assert "prep.seek_crypt_relic_power" not in ids
    assert "prep.seek_bandit_camp_power" not in ids
    assert "prep.seek_bandit_camp_via_route" not in ids
    assert "prep.seek_crypt_relic_via_route" not in ids


def test_coda_flags_survive_reload():
    _game, hero = _hero_after_warden()
    hero.location = "The Goblin Market"
    blob = encode_character_state(asdict(hero))
    restored = decode_character_state(blob)
    assert restored["quest_flags"].get("chapter_one_complete")
    assert not restored["quest_flags"].get("caldus_warden_victory_reported")
    # Rebuild from restored flags as a CharacterState via engine create + flags.
    game = GameEngine()
    again = game.create_character(2, "Reload", "human", "rogue")
    again.quest_flags.update(restored["quest_flags"])
    again.location = restored["location"]
    assert build_quest_context(again)["main_quest_step_id"] == "caldus_warden_victory_reported"
