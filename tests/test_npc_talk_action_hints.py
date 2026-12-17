"""Scene Context Talk hints must match living NPC OPTIONS chips (not stale bell defaults)."""

from __future__ import annotations

from app.director.scene_package import build_scene_package
from app.engine.service import GameEngine


def _npc_hint(pkg, npc_id: str) -> str:
    row = next(n for n in pkg["npcs_present"] if n["npc_id"] == npc_id)
    return row["talk_action_hint"]


def test_caldus_hint_follows_vault_tag_then_toll_coaching():
    game = GameEngine()
    hero = game.create_character(1, "Hint", "human", "fighter")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags["disc_clue_vault_of_echoes"] = True

    pkg = build_scene_package(hero)
    assert pkg is not None
    assert _npc_hint(pkg, "caldus") == "ask Caldus about the vault tag"
    bell = next(i for i in pkg["interactions"] if i["interaction_id"] == "shrine.talk_caldus_bell")
    assert bell["suggested_action_text"] == _npc_hint(pkg, "caldus")

    hero.quest_flags["bell_quest_accepted"] = True
    hero.quest_flags["pit_toll_carving_studied"] = True
    hero.quest_flags["sage_vault_toll_lore"] = True
    pkg2 = build_scene_package(hero)
    assert pkg2 is not None
    assert _npc_hint(pkg2, "caldus") == "ask Caldus about the Warden's tolls"
    assert "shrine.ask_caldus_warden_tolls" in {
        row["interaction_id"] for row in pkg2["interactions"]
    }


def test_caldus_hint_finishes_green_hand_before_bell_accept():
    """Smudge/bowl without lore — Talk must hit ask_green_hand, not generic bell accept."""
    game = GameEngine()
    hero = game.create_character(1, "Hint", "human", "fighter")
    hero.location = "The Shrine of the Forgotten"
    hero.quest_flags["disc_clue_shrine_of_the_forgotten"] = True
    hero.quest_flags["green_hand_smudged"] = True

    pkg = build_scene_package(hero)
    assert pkg is not None
    assert _npc_hint(pkg, "caldus") == "ask Caldus about the green hand"
    assert "shrine.ask_green_hand" in {row["interaction_id"] for row in pkg["interactions"]}
    ask = next(i for i in pkg["interactions"] if i["interaction_id"] == "shrine.ask_green_hand")
    assert ask["suggested_action_text"] == _npc_hint(pkg, "caldus")


def test_nib_hint_follows_bluff_after_persuasion_fails():
    game = GameEngine()
    hero = game.create_character(1, "Hint", "human", "rogue")
    hero.location = "The Goblin Market"
    hero.quest_flags["bell_quest_accepted"] = True
    hero.quest_flags["nib_bell_persuasion_failed"] = True
    hero.skill_proficiencies = ["Deception", "Persuasion"]

    pkg = build_scene_package(hero)
    assert pkg is not None
    hint = _npc_hint(pkg, "nib")
    assert hint == "ask Nib about the shrine bell; bluff"
    chip_ids = {row["interaction_id"] for row in pkg["interactions"]}
    chip_ids |= {row["interaction_id"] for row in pkg.get("ui_suggestions", [])}
    assert "market.bluff_nib_bell" in chip_ids


def test_nib_hint_offers_ledger_trade_when_eligible():
    game = GameEngine()
    hero = game.create_character(1, "Hint", "human", "fighter")
    hero.location = "The Goblin Market"
    hero.inventory = ["Shrine goods ledger"]
    hero.quest_flags["bell_quest_accepted"] = True
    hero.quest_flags["bandit_shrine_evidence"] = True

    pkg = build_scene_package(hero)
    assert pkg is not None
    assert _npc_hint(pkg, "nib") == "trade the Shrine goods ledger to Nib for the shrine bell"


def test_nib_hint_follows_ledger_confront():
    game = GameEngine()
    hero = game.create_character(1, "Hint", "human", "fighter")
    hero.location = "The Goblin Market"
    hero.inventory = ["Shrine goods ledger"]
    hero.quest_flags["bandit_shrine_evidence"] = True

    pkg = build_scene_package(hero)
    assert pkg is not None
    assert _npc_hint(pkg, "nib") == "confront Nib with the bandit ledger"
    assert "market.confront_ledger" in {row["interaction_id"] for row in pkg["interactions"]}


def test_nib_hint_follows_bounty_confront():
    game = GameEngine()
    hero = game.create_character(1, "Hint", "human", "fighter")
    hero.location = "The Goblin Market"
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags["bandit_bounty_read"] = True

    pkg = build_scene_package(hero)
    assert pkg is not None
    assert _npc_hint(pkg, "nib") == "confront Nib with the camp bounty"


def test_nib_hint_follows_green_hand_confront():
    game = GameEngine()
    hero = game.create_character(1, "Hint", "human", "fighter")
    hero.location = "The Goblin Market"
    hero.quest_flags["vault_unlocked"] = True
    hero.quest_flags["green_hand_lore"] = True

    pkg = build_scene_package(hero)
    assert pkg is not None
    assert _npc_hint(pkg, "nib") == "confront Nib with the green hand brand"
    assert "market.press_green_hand_brand" in {
        row["interaction_id"] for row in pkg["interactions"]
    }


def test_mara_hint_follows_brass_token():
    game = GameEngine()
    hero = game.create_character(1, "Hint", "human", "fighter")
    hero.location = "The Sunken Corridor"
    hero.quest_flags["disc_clue_sunken_corridor"] = True

    pkg = build_scene_package(hero)
    assert pkg is not None
    assert _npc_hint(pkg, "mara") == "ask Mara about the brass token"


def test_mara_hint_asks_tracks_only_after_disc_track():
    game = GameEngine()
    hero = game.create_character(1, "Hint", "human", "fighter")
    hero.location = "The Sunken Corridor"
    hero.quest_flags["shrine_trail_noted"] = True

    pkg = build_scene_package(hero)
    assert pkg is not None
    assert _npc_hint(pkg, "mara") == "talk to Mara"
    assert "corridor.inspect_tracks" in {row["interaction_id"] for row in pkg["interactions"]}
    assert "corridor.ask_mara_tracks" not in {row["interaction_id"] for row in pkg["interactions"]}

    hero.quest_flags["disc_track_sunken_corridor"] = True
    pkg2 = build_scene_package(hero)
    assert pkg2 is not None
    assert _npc_hint(pkg2, "mara") == "ask Mara about the wet footprints"
    assert "corridor.ask_mara_tracks" in {row["interaction_id"] for row in pkg2["interactions"]}
