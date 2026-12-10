"""Green hand lore → shrine travel + Nib Market confront OPTIONS (inspect/study is not a dead end)."""

from __future__ import annotations

from app.campaign_facts import record_fact_for_quest_flag
from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine


def _hero(location: str = "The Shrine of the Forgotten", **flags: bool):
    game = GameEngine()
    hero = game.create_character(1, "Brand", "human", "fighter")
    hero.location = location
    hero.quest_flags.update(flags)
    return game, hero


def test_green_hand_lore_opens_shrine_follow_and_market_press():
    game, hero = _hero(
        disc_clue_shrine_of_the_forgotten=True,
        green_hand_lore=True,
    )
    record_fact_for_quest_flag(hero, "green_hand_lore")

    shrine = build_scene_package(hero)
    assert shrine is not None
    shrine_ids = {row["interaction_id"] for row in shrine["interactions"]}
    assert "shrine.follow_green_hand_to_market" in shrine_ids
    assert any(
        "green hand" in fact.casefold() and "nib" in fact.casefold()
        for fact in shrine["description_facts"]
    )

    hero.location = "The Goblin Market"
    market = build_scene_package(hero)
    assert market is not None
    assert any(ix["interaction_id"] == "market.press_green_hand_brand" for ix in market["interactions"])
    assert any(
        "green hand" in fact.casefold() and "nib" in fact.casefold()
        for fact in market["description_facts"]
    )
    nib = next(n for n in market["npcs_present"] if n["npc_id"] == "nib")
    assert nib["talk_action_hint"] == "confront Nib with the green hand brand"


def test_press_nib_with_green_hand_persists_and_opens_market_options():
    game, hero = _hero(
        "The Goblin Market",
        green_hand_lore=True,
        bell_quest_accepted=True,
    )
    record_fact_for_quest_flag(hero, "green_hand_lore")

    result, _ = game.resolve_action(hero, "confront Nib with the green hand brand", None)
    assert result.state_changed
    assert hero.quest_flags.get("green_hand_pressed_on_nib")
    assert hero.quest_flags.get("bell_market_rumor")
    assert any(
        f.get("fact_id") == "bargain:nib:green_hand_brand_pressed"
        for f in (hero.campaign_facts or [])
    )
    assert any("green hand" in line.casefold() for line in result.events)

    pkg2 = build_scene_package(hero)
    assert pkg2 is not None
    assert all(ix["interaction_id"] != "market.press_green_hand_brand" for ix in pkg2["interactions"])
    assert any("already admitted" in fact.casefold() for fact in pkg2["description_facts"])
    assert any(
        row.get("fact_id") == "bargain:nib:green_hand_brand_pressed"
        and "pressed Nib" in str(row.get("summary") or "")
        for row in (pkg2.get("campaign_recall") or [])
    )

    talk, _ = game.resolve_action(hero, "talk to Nib", None)
    assert any("green hand" in line.casefold() for line in talk.events)


def test_green_hand_press_persists_across_reload_shape():
    game, hero = _hero(
        "The Goblin Market",
        green_hand_lore=True,
        bell_quest_accepted=True,
    )
    record_fact_for_quest_flag(hero, "green_hand_lore")
    game.resolve_action(hero, "confront Nib with the green hand brand", None)

    reloaded = hero
    assert reloaded.quest_flags["green_hand_pressed_on_nib"] is True
    pkg = build_scene_package(reloaded)
    assert pkg is not None
    assert "market.press_green_hand_brand" not in {
        row["interaction_id"] for row in pkg["interactions"]
    }
    assert any(
        f.get("fact_id") == "bargain:nib:green_hand_brand_pressed"
        for f in (reloaded.campaign_facts or [])
    )


def test_press_without_stall_clue_still_opens_rumor_to_caldus():
    """Green-hand press sets rumor without disc_clue_goblin_market — living sanction travel must still appear."""
    game, hero = _hero(
        "The Goblin Market",
        green_hand_lore=True,
    )
    record_fact_for_quest_flag(hero, "green_hand_lore")
    game.resolve_action(hero, "confront Nib with the green hand brand", None)
    assert hero.quest_flags.get("bell_market_rumor")
    assert not hero.quest_flags.get("disc_clue_goblin_market")

    pkg = build_scene_package(hero)
    assert pkg is not None
    ix_ids = {row["interaction_id"] for row in pkg["interactions"]}
    assert "market.take_rumor_to_caldus" in ix_ids
    assert "market.inspect_stall" in ix_ids
    assert any("caldus" in fact.casefold() and "sanction" in fact.casefold() for fact in pkg["description_facts"])
