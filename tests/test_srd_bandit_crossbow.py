"""A road bandit shoots the SRD light crossbow when the scimitar cannot reach.

The PDF is gitignored. CI checks the JSON. When the PDF is on disk, the
extract must match a fresh read. The scimitar line stays the melee profile.
"""

from __future__ import annotations

import json
import random
from pathlib import Path

import pytest

from app.engine.combat_positioning import monster_profile
from app.engine.encounters import MONSTERS, SRD_UNMAPPED_MONSTER_TRAITS, build_monster
from app.engine.service import GameEngine
from app.engine.srd_bandit_attacks import bandit_light_crossbow, bandit_scimitar
from tests.test_sprint35_1_progression_validation import _hero

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
EXTRACT_PATH = REPO / "data" / "srd" / "srd51_bandit_attacks.json"
PDF_PATH = REPO / "SRD_CC_v5.1.pdf"


def _load() -> dict:
    return json.loads(EXTRACT_PATH.read_text(encoding="utf-8"))


def test_extract_records_the_bandit_scimitar_and_light_crossbow():
    artifact = _load()
    scimitar = artifact["scimitar"]
    crossbow = artifact["light_crossbow"]
    assert scimitar["quote"].startswith("Scimitar. Melee Weapon Attack: +3")
    assert "1d6 + 1" in scimitar["quote"]
    assert crossbow["quote"].startswith("Light Crossbow. Ranged Weapon Attack: +3")
    assert "80 ft./320 ft." in crossbow["quote"]
    assert "1d8 + 1" in crossbow["quote"]
    assert crossbow["damage_type"] == "piercing"
    assert artifact["source_pdf"] == "SRD_CC_v5.1.pdf"
    bandit = MONSTERS["bandit"]
    assert (bandit.damage_dice, bandit.damage_bonus, bandit.attack_bonus) == (
        scimitar["damage_dice"],
        scimitar["damage_bonus"],
        scimitar["attack_bonus"],
    )
    assert bandit_scimitar()["reach_ft"] == 5
    assert bandit_light_crossbow() == crossbow
    profile = monster_profile("bandit")
    assert profile.preferred_melee is True
    assert (profile.ranged_normal_ft, profile.ranged_long_ft) == (
        crossbow["normal_range_ft"],
        crossbow["long_range_ft"],
    )
    assert (profile.ranged_damage_dice, profile.ranged_damage_bonus) == (
        crossbow["damage_dice"],
        crossbow["damage_bonus"],
    )
    assert monster_profile("goblin").ranged_damage_dice == ""
    notes = SRD_UNMAPPED_MONSTER_TRAITS["bandit"]
    assert any("70" in note for note in notes)
    assert not any("one damage profile" in note for note in notes)


def test_checked_in_bandit_attacks_match_pdf_when_present():
    if not PDF_PATH.is_file():
        pytest.skip("SRD_CC_v5.1.pdf is gitignored and is not in this checkout")
    from scripts.extract_srd51_bandit_attacks import build_artifact

    fresh = build_artifact(PDF_PATH)
    artifact = _load()
    assert fresh["scimitar"] == artifact["scimitar"]
    assert fresh["light_crossbow"] == artifact["light_crossbow"]


def _max_damage_hit(*faces: int):
    rolls = [15, *faces]

    def randint(_low, _high):
        return rolls.pop(0)

    return randint


def _fighter_in_reach(distance_ft: int):
    game = GameEngine(random.Random(1))
    hero = _hero("fighter")
    hero.in_combat = True
    hero.combat_turn = "enemy"
    hero.combat_distance_ft = distance_ft
    hero.armor_class = 5
    hero.hp = 40
    return game, hero


def test_bandit_shoots_the_crossbow_outside_scimitar_reach():
    game, hero = _fighter_in_reach(15)
    game.rng.randint = _max_damage_hit(8)
    events, _facts = game._enemy_turn(hero, build_monster("normal", "bandit"))
    assert any("ranged" in line.casefold() for line in events)
    assert hero.hp == 31  # 1d8 + 1
    assert hero.combat_distance_ft == 15


def test_bandit_uses_the_scimitar_in_reach():
    game, hero = _fighter_in_reach(5)
    game.rng.randint = _max_damage_hit(6)
    events, _facts = game._enemy_turn(hero, build_monster("normal", "bandit"))
    assert not any("ranged" in line.casefold() for line in events)
    assert hero.hp == 33  # 1d6 + 1


def test_goblin_ranged_attack_still_uses_the_shared_damage_profile():
    game, hero = _fighter_in_reach(30)
    game.rng.randint = _max_damage_hit(6)
    events, _facts = game._enemy_turn(hero, build_monster("normal", "goblin"))
    assert any("ranged" in line.casefold() for line in events)
    assert hero.hp == 32  # shortbow matches scimitar: 6 + 2
