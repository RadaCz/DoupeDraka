"""World continuity — Mara warning must shape the next river scene + survive reload."""

from __future__ import annotations

from dataclasses import asdict

from app.campaign_facts import recall_campaign_facts
from app.db import decode_character_state, encode_character_state
from app.director.chapter_one_catalog import CORRIDOR, RIVER
from app.director.scene_package import build_scene_package
from app.engine.equipment import load_character_state
from app.engine.service import GameEngine


def test_mara_warning_shapes_river_scene_after_travel_and_reload():
    game = GameEngine()
    hero = game.create_character(1, "Continuity", "human", "fighter")
    hero.location = CORRIDOR

    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    assert talk.state_changed
    assert hero.quest_flags.get("mara_warned")
    assert any(
        row.get("fact_id") == "warning:mara:waterway_danger" for row in hero.campaign_facts
    )

    travel, _ = game.resolve_action(hero, "travel to The Underground River", None)
    assert travel.state_changed or hero.location == RIVER
    assert hero.location == RIVER

    pkg = build_scene_package(hero)
    assert pkg is not None
    facts = " ".join(pkg["description_facts"]).casefold()
    assert "mara" in facts and ("warning" in facts or "track" in facts or "flood" in facts)
    recall = pkg.get("campaign_recall") or []
    assert any(row.get("fact_id") == "warning:mara:waterway_danger" for row in recall)
    assert any("mara" in str(row.get("summary", "")).casefold() for row in recall)

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get("mara_warned")
    assert restored.location == RIVER
    restored_pkg = build_scene_package(restored)
    assert restored_pkg is not None
    restored_facts = " ".join(restored_pkg["description_facts"]).casefold()
    assert "mara" in restored_facts
    assert any(
        row.get("fact_id") == "warning:mara:waterway_danger"
        for row in recall_campaign_facts(restored, location=RIVER)
    )

    # Return to Mara — she remembers the warning (no second first-warn mutation).
    restored.location = CORRIDOR
    again, _ = game.resolve_action(restored, "talk to Mara", None)
    assert again is not None
    assert restored.quest_flags.get("mara_warned")
    joined = " ".join(again.events).casefold()
    assert "water" in joined or "river" in joined or "ferry" in joined or "stalk" in joined

def test_mara_names_silt_heart_after_echo_silence():
    game = GameEngine()
    hero = game.create_character(1, "Vela", "human", "rogue")
    hero.location = CORRIDOR
    hero.quest_flags.update(
        {
            "chapter_one_complete": True,
            "caldus_warden_victory_reported": True,
            "mara_warned": True,
            "echo_ward_complete": True,
            "echo_ward_silenced": True,
            "green_hand_camp_fallout_complete": True,
        }
    )
    talk, _ = game.resolve_action(hero, "ask Mara about the deeper pulse", None)
    joined = " ".join(talk.events).casefold()
    assert talk.state_changed
    assert hero.quest_flags.get("waterway_silt_heart_named")
    assert "silt-heart" in joined or "silt heart" in joined
    assert "not yet named" not in joined
    assert hero.quest_flags.get("river_brass_scavenge_known")

    again, _ = game.resolve_action(hero, "talk to Mara", None)
    again_joined = " ".join(again.events).casefold()
    assert "not yet named" not in again_joined
    assert "silt-heart" in again_joined or "scavenger" in again_joined


def test_mara_chapter_coda_after_warden_report():
    game = GameEngine()
    hero = game.create_character(1, "Coda", "human", "fighter")
    hero.location = CORRIDOR
    hero.quest_flags.update(
        {
            "chapter_one_complete": True,
            "caldus_warden_victory_reported": True,
            "mara_warned": True,
            "mc_freed_prisoner": True,
            "river_chain_secured": True,
        }
    )

    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    assert talk is not None
    assert not talk.state_changed
    joined = " ".join(talk.events).casefold()
    assert "warden" in joined or "bells quiet" in joined or "caldus" in joined
    assert "scribe" in joined or "mercy" in joined or "vault" in joined
    assert "deeper pulse" in joined or "waterway" in joined
    # Must not re-issue the first waterway discovery warning.
    assert "new discovery" not in joined

    facts = " ".join(build_scene_package(hero)["description_facts"]).casefold()
    assert "warden" in facts or "bells quiet" in facts or "caldus" in facts
    assert "scribe" in facts or "mercy" in facts


def test_mara_chapter_coda_prompts_caldus_report_before_told():
    game = GameEngine()
    hero = game.create_character(1, "Prompt", "human", "fighter")
    hero.location = CORRIDOR
    hero.quest_flags["chapter_one_complete"] = True
    hero.quest_flags["mc_abandoned_prisoner"] = True

    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    joined = " ".join(talk.events).casefold()
    assert "tell caldus" in joined or "warden fell" in joined
    assert "chains" in joined or "prisoner" in joined
    assert not talk.state_changed
    assert not hero.quest_flags.get("mara_warned")


def test_mara_coda_recalls_echo_vault_bell_prep():
    """Optional Echo vault prep must reach Mara after the Warden report — not only Caldus."""
    from app.campaign_facts import record_fact_for_quest_flag
    from app.engine.chapter_one_prep import FLAG_WARDEN_BELL_WEAKNESS

    game = GameEngine()
    hero = game.create_character(1, "EchoCoda", "human", "wizard")
    hero.location = CORRIDOR
    hero.quest_flags.update(
        {
            "chapter_one_complete": True,
            "caldus_warden_victory_reported": True,
            "mara_warned": True,
            FLAG_WARDEN_BELL_WEAKNESS: True,
        }
    )
    assert record_fact_for_quest_flag(hero, FLAG_WARDEN_BELL_WEAKNESS)

    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    joined = " ".join(talk.events).casefold()
    assert "echo" in joined
    assert "bell" in joined
    assert "first strike" in joined or "warden" in joined

    pkg = build_scene_package(hero)
    facts = " ".join(pkg["description_facts"]).casefold()
    assert "echo" in facts
    assert "bell" in facts
    recall_ids = {row.get("fact_id") for row in (pkg.get("campaign_recall") or [])}
    assert "prep:vault:echo_shard_bell_weakness" in recall_ids


def test_mara_midchapter_senses_echo_vault_prep():
    from app.engine.chapter_one_prep import FLAG_WARDEN_BELL_WEAKNESS

    game = GameEngine()
    hero = game.create_character(1, "EchoPrep", "human", "wizard")
    hero.location = CORRIDOR
    hero.quest_flags.update(
        {
            "mara_warned": True,
            "heard_waterway_danger": True,
            FLAG_WARDEN_BELL_WEAKNESS: True,
        }
    )
    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    joined = " ".join(talk.events).casefold()
    assert "echo" in joined
    assert "bell" in joined or "vault" in joined
    assert "first strike" in joined or "warden" in joined

    facts = " ".join(build_scene_package(hero)["description_facts"]).casefold()
    assert "echo" in facts


def test_mara_chapter_coda_after_report_without_captive_fork():
    """Refuse-path finish skips Vault captive; Mara still names the Warden report."""
    game = GameEngine()
    hero = game.create_character(1, "RefuseCoda", "human", "fighter")
    hero.location = CORRIDOR
    hero.quest_flags.update(
        {
            "chapter_one_complete": True,
            "caldus_warden_victory_reported": True,
            "mc_refused_bandit": True,
            "mc_bandit_refuse_iou_collected": True,
        }
    )

    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    assert talk is not None
    assert not talk.state_changed
    joined = " ".join(talk.events).casefold()
    assert "bells quiet" in joined or "warden fell" in joined
    assert "deeper pulse" in joined or "waterway" in joined
    assert "scribe" not in joined and "chains still hang" not in joined
    # Bandit refuse + IOU hush must reach Mara (same world memory Caldus/Nib already use).
    assert "hush" in joined or "iou" in joined or "hard justice" in joined

    facts = " ".join(build_scene_package(hero)["description_facts"]).casefold()
    assert "bells quiet" in facts or "warden fell" in facts
    assert "scribe" not in facts
    assert "abandoned prisoners" not in facts
    assert "hush" in facts or "iou" in facts or "hard justice" in facts


def test_mara_corridor_recalls_refuse_iou_after_reload():
    """Stored refuse/IOU facts shape Mara talk + corridor recall and survive reload."""
    from app.campaign_facts import record_fact_for_quest_flag

    game = GameEngine()
    hero = game.create_character(1, "RefuseMemory", "human", "fighter")
    hero.location = CORRIDOR
    hero.quest_flags.update(
        {
            "chapter_one_complete": True,
            "caldus_warden_victory_reported": True,
            "mc_refused_bandit": True,
            "mc_bandit_refuse_iou_collected": True,
        }
    )
    assert record_fact_for_quest_flag(hero, "mc_refused_bandit")
    assert record_fact_for_quest_flag(hero, "mc_bandit_refuse_iou_collected")

    talk, _ = game.resolve_action(hero, "talk to Mara", None)
    assert talk is not None
    assert not talk.state_changed
    joined = " ".join(talk.events).casefold()
    assert "hush" in joined or "iou" in joined
    assert "hard justice" in joined or "refused" in joined

    pkg = build_scene_package(hero)
    facts = " ".join(pkg["description_facts"]).casefold()
    assert "hush" in facts or "iou" in facts
    recall = pkg.get("campaign_recall") or []
    recall_ids = {row.get("fact_id") for row in recall}
    assert "moral:bandit_camp:refused_wounded_bandit" in recall_ids
    assert "bargain:nib:refuse_iou_hush" in recall_ids
    assert any(
        row.get("fact_id") == "bargain:nib:refuse_iou_hush"
        for row in recall_campaign_facts(hero, location=CORRIDOR, npc_id="mara")
    )

    payload = encode_character_state(asdict(hero))
    restored = load_character_state(decode_character_state(payload))
    assert restored.quest_flags.get("mc_bandit_refuse_iou_collected")
    restored.location = CORRIDOR
    restored_pkg = build_scene_package(restored)
    restored_facts = " ".join(restored_pkg["description_facts"]).casefold()
    assert "hush" in restored_facts or "iou" in restored_facts
    again, _ = game.resolve_action(restored, "talk to Mara", None)
    again_joined = " ".join(again.events).casefold()
    assert "hush" in again_joined or "iou" in again_joined
    assert not again.state_changed
