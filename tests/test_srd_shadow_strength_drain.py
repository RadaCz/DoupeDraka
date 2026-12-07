"""A shadow hit drains Strength until a rest. The new shadow is not spawned.

The PDF is gitignored. CI checks the JSON. Weapon damage on the shadow
template stays 2d6+2. The 1d4 is the Strength loss from the extract.
"""

from __future__ import annotations

import json
import random
from pathlib import Path

import pytest

from app.engine.encounters import MONSTERS, SRD_UNMAPPED_MONSTER_TRAITS, build_monster
from app.engine.service import GameEngine
from app.engine.srd_shadow_drain import shadow_strength_drain
from tests.test_spells import create_hero

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
EXTRACT_PATH = REPO / "data" / "srd" / "srd51_shadow_strength_drain.json"
PDF_PATH = REPO / "SRD_CC_v5.1.pdf"


def _load() -> dict:
    return json.loads(EXTRACT_PATH.read_text(encoding="utf-8"))


def _queue(values: list[int]):
    pending = list(values)

    def randint(_low: int, _high: int) -> int:
        if not pending:
            raise AssertionError("dice queue ran out")
        return pending.pop(0)

    return randint


def _shadow_fight():
    game = GameEngine(random.Random(1))
    hero = create_hero("fighter")
    hero.in_combat = True
    hero.combat_turn = "enemy"
    hero.combat_distance_ft = 5
    hero.armor_class = 5
    hero.hp = 40
    hero.max_hp = 40
    return game, hero


def test_extract_records_strength_drain_and_the_unspawned_shadow():
    artifact = _load()
    assert artifact["strength_dice"] == "1d4"
    assert artifact["damage_dice"] == "2d6"
    assert artifact["damage_bonus"] == 2
    assert "reduced by 1d4" in artifact["quote"]
    assert "short or long rest" in artifact["quote"]
    assert artifact["spawn_on_death"]["implemented"] is False
    assert shadow_strength_drain()["dies_at_strength"] == 0
    shadow = MONSTERS["shadow"]
    assert (shadow.attack_bonus, shadow.damage_dice, shadow.damage_bonus) == (
        artifact["attack_bonus"],
        artifact["damage_dice"],
        artifact["damage_bonus"],
    )
    notes = " ".join(SRD_UNMAPPED_MONSTER_TRAITS["shadow"])
    assert "second creature" in notes
    assert "no ability-drain" not in notes


def test_checked_in_strength_drain_matches_pdf_when_present():
    if not PDF_PATH.is_file():
        pytest.skip("SRD_CC_v5.1.pdf is gitignored and is not in this checkout")
    from scripts.extract_srd51_shadow_strength_drain import build_artifact

    fresh = build_artifact(PDF_PATH)
    assert fresh["quote"] == _load()["quote"]
    assert fresh["strength_dice"] == _load()["strength_dice"]


def test_shadow_hit_drains_strength_until_a_short_rest():
    game, hero = _shadow_fight()
    hero.abilities["strength"] = 12
    game.rng.randint = _queue([15, 3, 4, 2])
    events, _facts = game._enemy_turn(hero, build_monster("normal", "shadow"))
    assert any("Strength Drain" in line for line in events)
    assert hero.abilities["strength"] == 10
    assert hero.ability_drain["strength"] == 2
    assert hero.hp == 31

    hero.in_combat = False
    hero.location = "The Whispering Cellar"
    game.rng.randint = _queue([10])
    rest, _monster = game.resolve_action(hero, "short rest", None)
    assert rest.state_changed
    assert rest.rest_facts["hit_die"] == 10
    assert hero.abilities["strength"] == 12
    assert hero.ability_drain == {}
    assert any("strength returns to 12" in line for line in rest.events)


def test_shadow_strength_zero_uses_the_existing_defeat():
    game, hero = _shadow_fight()
    hero.abilities["strength"] = 1
    hero.hp = 30
    game.rng.randint = _queue([15, 1, 1, 4])
    events, _facts = game._enemy_turn(hero, build_monster("normal", "shadow"))
    text = " ".join(events)
    assert "kills you" in text
    assert "Whispering Cellar" in text
    assert "rises from the corpse" not in text
    assert hero.abilities["strength"] == 0
    assert hero.ability_drain["strength"] == 1
    assert hero.hp == 1
    assert hero.in_combat is False


def test_shadow_miss_does_not_drain_strength():
    game, hero = _shadow_fight()
    hero.abilities["strength"] = 12
    game.rng.randint = _queue([1])
    events, _facts = game._enemy_turn(hero, build_monster("normal", "shadow"))
    assert not any("Strength Drain" in line for line in events)
    assert hero.abilities["strength"] == 12
    assert hero.ability_drain == {}


def test_long_rest_returns_drained_strength():
    game = GameEngine(random.Random(1))
    hero = create_hero("fighter")
    hero.location = "The Shrine of the Forgotten"
    hero.abilities["strength"] = 8
    hero.ability_drain = {"strength": 4}
    hero.hp = hero.max_hp
    result, _monster = game.resolve_action(hero, "rest", None)
    assert result.state_changed
    assert hero.abilities["strength"] == 12
    assert hero.ability_drain == {}
    assert any("strength returns to 12" in line for line in result.events)
