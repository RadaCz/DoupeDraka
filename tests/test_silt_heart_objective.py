"""Quest overlay after the silt-heart echo settles — no dead objective screen."""

from app.director.chapter_one_catalog import build_quest_context
from app.engine.quests import chapter_one_objective_overlay
from app.engine.service import GameEngine


def _post_echo_hero(**extra):
    game = GameEngine()
    hero = game.create_character(1, "Vela", "halfling", "rogue")
    hero.quest_flags.update(
        {
            "green_hand_campaign_complete": True,
            "echo_ward_complete": True,
            "silt_heart_echo_settled": True,
        }
    )
    hero.quest_flags.update(extra)
    return game, hero


def test_settled_silt_points_at_nib_when_ledger_hush_active():
    _game, hero = _post_echo_hero(soft_ledger_silt_crossing_hush=True)
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Collect the Soft Ledger hush at Nib's stall"
    hero.quest_flags["waterway_river_ledger_closed"] = True
    hero.quest_flags["waterway_pilgrim_watch_complete"] = True
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Collect the Soft Ledger hush at Nib's stall"
    assert overlay["objective_location"] == "The Goblin Market"


def test_settled_silt_points_at_shrine_without_hush():
    _game, hero = _post_echo_hero()
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Tell Caldus the silt-heart stilled"


def test_warden_coda_objective_deferred_while_silt_heart_open():
    from app.engine.river_brass_scavenge import FLAG_RIVER_COMPLETE, FLAG_RIVER_KNOWN
    from app.engine.silt_heart_echo import FLAG_FIGHT_ENGAGED

    _game, hero = _post_echo_hero(
        chapter_one_complete=True,
        waterway_silt_heart_named=True,
    )
    hero.quest_flags[FLAG_RIVER_KNOWN] = True
    hero.quest_flags[FLAG_RIVER_COMPLETE] = True
    hero.quest_flags.pop("silt_heart_echo_settled")
    overlay = chapter_one_objective_overlay(hero)
    assert "Warden" not in overlay.get("objective_label", "")
    assert "silt" in overlay["objective_label"].casefold()

    hero.quest_flags[FLAG_FIGHT_ENGAGED] = True
    overlay = chapter_one_objective_overlay(hero)
    assert "Warden" not in overlay.get("objective_label", "")


def test_quest_context_not_empty_after_full_campaign_and_silt():
    _game, hero = _post_echo_hero(
        soft_ledger_silt_crossing_hush=True,
        waterway_river_ledger_closed=True,
        waterway_pilgrim_watch_complete=True,
    )
    ctx = build_quest_context(hero)
    assert ctx.get("objective_label") == "Collect the Soft Ledger hush at Nib's stall"