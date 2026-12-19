"""River ledger close + pilgrim watch after silt-heart — forward campaign pull."""

from app.engine.service import GameEngine
from app.engine.quests import chapter_one_objective_overlay
from app.engine.waterway_silt_coda import (
    FLAG_LEDGER_CLOSED,
    FLAG_PILGRIM_WATCH_COMPLETE,
    try_close_waterway_ledger_at_caldus,
    try_pilgrim_watch_patrol,
)


def _post_silt_hero(**extra):
    game = GameEngine()
    hero = game.create_character(1, "Vela", "halfling", "rogue")
    hero.quest_flags.update(
        {
            "green_hand_campaign_complete": True,
            "echo_ward_complete": True,
            "silt_heart_echo_settled": True,
            "silt_heart_echo_quiet": True,
        }
    )
    hero.quest_flags.update(extra)
    return game, hero


def test_caldus_closes_river_ledger_after_silt():
    game, hero = _post_silt_hero()
    hero.location = "The Shrine of the Forgotten"
    result, _ = try_close_waterway_ledger_at_caldus(
        game, hero, "talk to Caldus about the silt-heart stilled"
    )
    assert result is not None
    assert hero.quest_flags.get(FLAG_LEDGER_CLOSED)
    assert hero.quest_flags.get("waterway_pilgrim_watch_named")
    assert "You gain 60 XP" in " ".join(result.events)


def test_pilgrim_watch_after_ledger_close():
    game, hero = _post_silt_hero(waterway_river_ledger_closed=True, waterway_pilgrim_watch_named=True)
    hero.location = "The Sunken Corridor"
    hero.abilities = dict(hero.abilities or {})
    hero.abilities["wisdom"] = 18
    result = try_pilgrim_watch_patrol(game, hero, "walk the pilgrim watch in the corridor")
    assert result is not None
    assert hero.quest_flags.get(FLAG_PILGRIM_WATCH_COMPLETE)
    assert any("Survival check" in line for line in result.events)


def test_green_hand_router_returns_pilgrim_watch_tuple():
    from app.engine.green_hand_arc import try_green_hand_arc

    game, hero = _post_silt_hero(
        waterway_river_ledger_closed=True,
        waterway_pilgrim_watch_named=True,
    )
    hero.location = "The Sunken Corridor"
    routed = try_green_hand_arc(game, hero, "walk the pilgrim watch in the corridor", None)
    assert routed is not None
    result, monster = routed
    assert result is not None
    assert hero.quest_flags.get(FLAG_PILGRIM_WATCH_COMPLETE)


def test_objective_chain_after_silt_settle():
    _game, hero = _post_silt_hero()
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Tell Caldus the silt-heart stilled"

    hero.quest_flags["waterway_river_ledger_closed"] = True
    hero.quest_flags["waterway_pilgrim_watch_named"] = True
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Walk the pilgrim watch"

    hero.quest_flags["waterway_pilgrim_watch_complete"] = True
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Hear the market fence line"


def test_resolve_action_hush_beats_stale_bandit_ledger_bargain():
    """Router must not let early nib_ledger_bargain swallow post-coda hush chips."""
    from app.engine.srd_chapter_one_facts import BANDIT_SHRINE_EVIDENCE_FLAG
    from app.engine.waterway_silt_coda import FLAG_HUSH_COLLECTED

    game, hero = _post_silt_hero(
        waterway_river_ledger_closed=True,
        waterway_pilgrim_watch_named=True,
        waterway_pilgrim_watch_complete=True,
        soft_ledger_silt_crossing_hush=True,
        **{BANDIT_SHRINE_EVIDENCE_FLAG: True},
    )
    hero.location = "The Goblin Market"
    hero.inventory.extend(["Shrine goods ledger", "healing potion"])
    result, _ = game.resolve_action(
        hero, "talk to Nib about the Soft Ledger hush", None
    )
    assert result.state_changed
    assert hero.quest_flags.get(FLAG_HUSH_COLLECTED)
    assert not any("spread the Shrine goods ledger" in line for line in result.events)


def test_collect_silt_hush_via_nib_talk():
    from app.engine.npc_interactions import resolve_npc_talk
    from app.engine.waterway_silt_coda import (
        FLAG_HUSH_COLLECTED,
        try_collect_silt_market_hush_at_nib,
    )

    game, hero = _post_silt_hero(
        waterway_river_ledger_closed=True,
        waterway_pilgrim_watch_named=True,
        waterway_pilgrim_watch_complete=True,
        soft_ledger_silt_crossing_hush=True,
    )
    hero.location = "The Goblin Market"
    hero.inventory.append("healing potion")
    result = try_collect_silt_market_hush_at_nib(
        hero, "talk to Nib about the Soft Ledger hush", level_up=game._level_up
    )
    assert result is not None and result.state_changed
    assert hero.quest_flags.get(FLAG_HUSH_COLLECTED)
    assert any("hush" in line.casefold() for line in result.events)

    routed = resolve_npc_talk(
        hero,
        "talk to Nib about the market fence line",
        "nib",
        level_up=game._level_up,
    )
    assert routed.state_changed
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Recover Nib's wet brass chalk"


def test_hear_fence_line_after_hush_collected():
    from app.engine.waterway_silt_coda import (
        FLAG_FENCE_HEARD,
        FLAG_HUSH_COLLECTED,
        try_hear_waterway_market_fence_line_at_nib,
    )

    game, hero = _post_silt_hero(
        waterway_river_ledger_closed=True,
        waterway_pilgrim_watch_complete=True,
        soft_ledger_silt_crossing_hush=True,
        soft_ledger_silt_market_hush_collected=True,
    )
    hero.location = "The Goblin Market"
    assert hero.quest_flags.get(FLAG_HUSH_COLLECTED)
    result = try_hear_waterway_market_fence_line_at_nib(
        hero, "talk to Nib about the market fence line", level_up=game._level_up
    )
    assert result is not None and hero.quest_flags.get(FLAG_FENCE_HEARD)
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Recover Nib's wet brass chalk"


def test_fence_chalk_cleric_guidance_chip_casts_before_check(monkeypatch):
    from app.engine.spells import spell_is_castable
    from app.engine.waterway_silt_coda import FLAG_CHALK_SECURED, try_search_waterway_fence_chalk

    game, hero = _post_silt_hero(
        waterway_river_ledger_closed=True,
        waterway_pilgrim_watch_complete=True,
        soft_ledger_silt_crossing_hush=True,
        soft_ledger_silt_market_hush_collected=True,
        waterway_market_fence_line_heard=True,
    )
    hero = game.create_character(1, "Pulse", "human", "cleric")
    hero.quest_flags.update(
        {
            "green_hand_campaign_complete": True,
            "echo_ward_complete": True,
            "silt_heart_echo_settled": True,
            "silt_heart_echo_quiet": True,
            "waterway_river_ledger_closed": True,
            "waterway_pilgrim_watch_complete": True,
            "soft_ledger_silt_crossing_hush": True,
            "soft_ledger_silt_market_hush_collected": True,
            "waterway_market_fence_line_heard": True,
        }
    )
    hero.location = "The Goblin Market"
    assert spell_is_castable(hero, "Guidance")

    def _always_pass(self, character, skill, dc):
        from types import SimpleNamespace

        return SimpleNamespace(total=20), True, " (+1 Guidance)"

    monkeypatch.setattr(game, "skill_check", _always_pass.__get__(game, GameEngine))
    result = try_search_waterway_fence_chalk(
        game, hero, "search the fence board for wet brass chalk with Guidance"
    )
    assert result is not None
    joined = " ".join(result.events)
    assert "Guidance" in joined
    assert hero.quest_flags.get(FLAG_CHALK_SECURED)


def test_fence_chalk_search_and_gossip_seal_objectives(monkeypatch):
    from app.engine.waterway_silt_coda import (
        FLAG_CHALK_SECURED,
        FLAG_GOSSIP_SEALED,
        try_search_waterway_fence_chalk,
        try_seal_waterway_gossip_at_caldus,
    )

    game, hero = _post_silt_hero(
        waterway_river_ledger_closed=True,
        waterway_pilgrim_watch_complete=True,
        soft_ledger_silt_crossing_hush=True,
        soft_ledger_silt_market_hush_collected=True,
        waterway_market_fence_line_heard=True,
    )
    hero.location = "The Goblin Market"
    hero.inventory.append("thieves' tools")

    def _always_pass(self, character, skill, dc):
        from types import SimpleNamespace

        return SimpleNamespace(total=20), True, ""

    monkeypatch.setattr(game, "skill_check", _always_pass.__get__(game, GameEngine))
    result = try_search_waterway_fence_chalk(
        game, hero, "pick the fence board for wet brass chalk with thieves' tools"
    )
    assert result is not None and hero.quest_flags.get(FLAG_CHALK_SECURED)
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Seal the market gossip with Caldus"

    hero.location = "The Shrine of the Forgotten"
    seal = try_seal_waterway_gossip_at_caldus(
        hero,
        "tell Caldus to seal the market gossip with the wet brass chalk",
        engine=game,
    )
    assert seal is not None and hero.quest_flags.get(FLAG_GOSSIP_SEALED)
    assert hero.quest_flags.get("waterway_silt_breach_known")
    overlay = chapter_one_objective_overlay(hero)
    assert overlay["objective_label"] == "Scout the ferry silt breach"