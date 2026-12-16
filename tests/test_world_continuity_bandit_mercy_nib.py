"""World continuity — bandit-camp mercy must shape Market/Shrine scenes + survive reload."""

from __future__ import annotations

from dataclasses import asdict

from app.campaign_facts import recall_campaign_facts
from app.db import decode_character_state, encode_character_state
from app.director.scene_package import build_scene_package
from app.engine.equipment import load_character_state
from app.engine.economy_balance import (
    BANDIT_REFUSE_POTION_SURCHARGE_GP,
    HEALING_POTION_PRICE_GP,
    bandit_refuse_heat_active,
    healing_potion_price_gp,
)
from app.engine.service import GameEngine
from app.engine.shop import shop_catalog_message

BANDIT = "The Bandit Camp"
MARKET = "The Goblin Market"
SHRINE = "The Shrine of the Forgotten"
CORRIDOR = "The Sunken Corridor"
MERCY_FACT = "moral:bandit_camp:helped_wounded_bandit"
REFUSE_FACT = "moral:bandit_camp:refused_wounded_bandit"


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


def test_bandit_refuse_shapes_market_heat_and_paired_npc_recall():
    game = GameEngine()
    hero = game.create_character(1, "Refuse", "human", "fighter")
    hero.location = BANDIT
    hero.quest_flags["bandit_bounty_read"] = True

    refuse, _ = game.resolve_action(hero, "ignore the wounded bandit", None)
    assert refuse.state_changed
    assert hero.quest_flags.get("mc_refused_bandit")
    assert any(row.get("fact_id") == REFUSE_FACT for row in hero.campaign_facts)
    assert bandit_refuse_heat_active(hero.quest_flags)

    scrap, _ = game.resolve_action(hero, "search the bloodstained scrap", None)
    assert scrap.state_changed

    travel, _ = game.resolve_action(hero, "travel to The Goblin Market", None)
    assert hero.location == MARKET
    assert healing_potion_price_gp(hero.quest_flags) == (
        HEALING_POTION_PRICE_GP + BANDIT_REFUSE_POTION_SURCHARGE_GP
    )
    assert f"{HEALING_POTION_PRICE_GP + BANDIT_REFUSE_POTION_SURCHARGE_GP} gp" in shop_catalog_message(
        hero
    )

    nib_talk, _ = game.resolve_action(hero, "talk to Nib", None)
    nib_blob = " ".join(nib_talk.events)
    assert str(HEALING_POTION_PRICE_GP + BANDIT_REFUSE_POTION_SURCHARGE_GP) in nib_blob
    assert "iou" in nib_blob.casefold() or "refus" in nib_blob.casefold()

    assert any(
        row.get("fact_id") == REFUSE_FACT
        for row in recall_campaign_facts(hero, location=MARKET, npc_id="nib")
    )
    assert not any(
        row.get("fact_id") == REFUSE_FACT
        for row in recall_campaign_facts(hero, location=SHRINE, npc_id="caldus")
    )

    press, _ = game.resolve_action(hero, "press Nib with the bloodstained IOU", None)
    assert press.state_changed
    assert not bandit_refuse_heat_active(hero.quest_flags)
    assert healing_potion_price_gp(hero.quest_flags) == HEALING_POTION_PRICE_GP

    hero.location = CORRIDOR
    hero.quest_flags["mara_warned"] = True
    mara_talk, _ = game.resolve_action(hero, "Ask Mara what she remembers", None)
    mara_blob = " ".join(mara_talk.events).casefold()
    assert "refus" in mara_blob or "hard" in mara_blob or "iou" in mara_blob
    assert any(
        row.get("fact_id") == REFUSE_FACT
        for row in recall_campaign_facts(hero, location=CORRIDOR, npc_id="mara")
    )

    hero.location = SHRINE
    hero.quest_flags["mc_respected_altar"] = True
    hero.hp = max(1, hero.max_hp - 4)
    before_hp = hero.hp
    caldus, _ = game.resolve_action(hero, "talk to Caldus", None)
    assert hero.hp > before_hp
    assert any(
        row.get("fact_id") == "bargain:nib:refuse_iou_hush"
        for row in recall_campaign_facts(hero, location=SHRINE, npc_id="caldus")
    )

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get("mc_bandit_refuse_iou_collected")
    assert healing_potion_price_gp(restored.quest_flags) == HEALING_POTION_PRICE_GP
