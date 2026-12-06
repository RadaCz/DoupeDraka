"""World continuity — bandit-camp mercy must shape Market/Shrine scenes + survive reload."""

from __future__ import annotations

from dataclasses import asdict

from app.campaign_facts import recall_campaign_facts
from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.equipment import load_character_state
from app.engine.service import GameEngine

BANDIT = "The Bandit Camp"
MARKET = "The Goblin Market"
SHRINE = "The Shrine of the Forgotten"
MERCY_FACT = "moral:bandit_camp:helped_wounded_bandit"


def test_bandit_mercy_shapes_market_and_shrine_after_travel_and_reload():
    game = GameEngine()
    hero = game.create_character(1, "Mercy", "human", "fighter")
    hero.location = BANDIT
    hero.inventory.append("healing potion")

    help_turn, _ = game.resolve_action(hero, "help the bandit", None)
    assert help_turn.state_changed
    assert hero.quest_flags.get("mc_helped_bandit")
    assert hero.quest_flags.get("mc_bandit_owed")
    assert any(row.get("fact_id") == MERCY_FACT for row in hero.campaign_facts)

    camp_pkg = build_scene_package(hero)
    assert camp_pkg is not None
    camp_facts = " ".join(camp_pkg["description_facts"]).casefold()
    assert "mercy" in camp_facts or "nib" in camp_facts

    travel, _ = game.resolve_action(hero, "travel to The Goblin Market", None)
    assert travel.state_changed or hero.location == MARKET
    assert hero.location == MARKET

    market_pkg = build_scene_package(hero)
    assert market_pkg is not None
    market_facts = " ".join(market_pkg["description_facts"]).casefold()
    assert "nib" in market_facts and ("mercy" in market_facts or "potion" in market_facts)
    assert any(row.get("fact_id") == MERCY_FACT for row in (market_pkg.get("campaign_recall") or []))
    assert any("mercy" in str(row.get("summary", "")).casefold() for row in market_pkg["campaign_recall"])

    talk, _ = game.resolve_action(hero, "talk to Nib", None)
    joined = " ".join(talk.events).casefold()
    assert "mercy" in joined or "bandit" in joined or "potion" in joined

    # Clarification / absent talk must not clear the mercy flag.
    absent, _ = game.resolve_action(hero, "talk to Mara", None)
    assert not absent.state_changed
    assert hero.quest_flags.get("mc_helped_bandit")

    shrine_travel, _ = game.resolve_action(hero, "travel to The Shrine of the Forgotten", None)
    assert shrine_travel.state_changed or hero.location == SHRINE
    assert hero.location == SHRINE

    shrine_pkg = build_scene_package(hero)
    assert shrine_pkg is not None
    shrine_facts = " ".join(shrine_pkg["description_facts"]).casefold()
    assert "caldus" in shrine_facts and ("mercy" in shrine_facts or "bandit" in shrine_facts)
    assert any(row.get("fact_id") == MERCY_FACT for row in (shrine_pkg.get("campaign_recall") or []))

    caldus, _ = game.resolve_action(hero, "talk to Caldus", None)
    caldus_blob = " ".join(caldus.events).casefold()
    assert "mercy" in caldus_blob or "bandit" in caldus_blob or "nib" in caldus_blob

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get("mc_helped_bandit")
    assert restored.quest_flags.get("mc_bandit_owed")
    assert restored.location == SHRINE
    restored_pkg = build_scene_package(restored)
    assert restored_pkg is not None
    assert "mercy" in " ".join(restored_pkg["description_facts"]).casefold() or "bandit" in " ".join(
        restored_pkg["description_facts"]
    ).casefold()
    assert any(
        row.get("fact_id") == MERCY_FACT
        for row in recall_campaign_facts(restored, location=SHRINE)
    )
    assert any(
        row.get("fact_id") == MERCY_FACT
        for row in recall_campaign_facts(restored, location=MARKET, npc_id="nib")
    )
