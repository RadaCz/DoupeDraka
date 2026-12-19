"""Shrine quest talk chips must follow catalog Caldus hint — no scenes flag tree."""

from __future__ import annotations

from pathlib import Path

from app.director.chapter_one_catalog import _caldus_talk_action_hint
from app.director.scene_package import build_scene_package
from app.director.chapter_one_scenes import SHRINE
from app.engine.service import GameEngine

REPO = Path(__file__).resolve().parents[1]
SCENES = REPO / "app" / "director" / "chapter_one_scenes.py"


def test_chapter_one_scenes_shrine_talk_delegates_to_catalog():
    text = SCENES.read_text(encoding="utf-8")
    block = text.split("def _shrine_npc_talk")[1].split("def suggestions_for_vault")[0]
    assert "caldus_priority_talk_suggestion" in block
    assert "bell_quest_accepted" not in block
    assert "vault_hint_given" not in block


def test_shrine_priority_chip_action_matches_talk_hint():
    game = GameEngine()
    hero = game.create_character(1, "Shrine", "human", "fighter")
    hero.location = SHRINE
    hero.quest_flags["bell_quest_accepted"] = True
    hero.quest_flags["bell_acquired"] = True
    hero.inventory.append("Shrine bell")
    pkg = build_scene_package(hero)
    hint = _caldus_talk_action_hint(hero)
    chips = {
        row["action"]: row["interaction_id"]
        for row in pkg["ui_suggestions"]
        if row["interaction_id"] in {
            "shrine.return_bell",
            "shrine.talk_caldus_bell",
            "shrine.talk_caldus_vault",
        }
    }
    assert hint in chips


def test_shrine_priority_chip_after_warden_points_at_green_hand_accept():
    game = GameEngine()
    hero = game.create_character(1, "Shrine", "human", "fighter")
    hero.location = SHRINE
    hero.quest_flags["chapter_one_complete"] = True
    hero.quest_flags["caldus_warden_victory_reported"] = True
    pkg = build_scene_package(hero)
    hint = _caldus_talk_action_hint(hero)
    chips = {
        row["action"]: row["interaction_id"]
        for row in pkg["ui_suggestions"]
        if row["interaction_id"] == "shrine.accept_green_hand_toll"
    }
    assert hint == "ask Caldus about the green hand tolls"
    assert chips.get(hint) == "shrine.accept_green_hand_toll"