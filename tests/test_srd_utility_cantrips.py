"""Guidance, Light, Mage Hand, and Spare the Dying cast from the SRD extract.

Light keeps its 20-foot wording in the extract. This map has no darkness, so
the cast grants advantage on the next Perception check instead. Mage Hand
does not move the pack. Guidance rolls its d4 when cast. Spare the Dying
does not open death saves.
"""

from __future__ import annotations

import json
import random
from pathlib import Path

import pytest

from app.engine.character_creation import default_spell_picks
from app.engine.service import GameEngine
from app.engine.spells import MODELED_SPELL_EFFECTS, SPELL_UNMAPPED_RIDERS
from tests.test_spells import create_hero

pytestmark = pytest.mark.regress

REPO = Path(__file__).resolve().parents[1]
EXTRACT_PATH = REPO / "data" / "srd" / "srd51_utility_cantrips.json"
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


def test_extract_records_the_four_utility_cantrips():
    cantrips = _load()["cantrips"]
    assert set(cantrips) == {"guidance", "light", "mage_hand", "spare_the_dying"}
    assert "roll a d4" in cantrips["guidance"]["body"]
    assert "20-foot radius" in cantrips["light"]["body"]
    assert "can't attack" in cantrips["mage_hand"]["body"]
    assert "0 hit points" in cantrips["spare_the_dying"]["body"]
    assert "Sanctuary" not in MODELED_SPELL_EFFECTS
    for name in ("Guidance", "Light", "Mage Hand", "Spare the Dying"):
        assert name in MODELED_SPELL_EFFECTS
        assert SPELL_UNMAPPED_RIDERS[name]


def test_checked_in_cantrips_match_pdf_when_present():
    if not PDF_PATH.is_file():
        pytest.skip("SRD_CC_v5.1.pdf is gitignored and is not in this checkout")
    from scripts.extract_srd51_utility_cantrips import build_artifact

    fresh = build_artifact(PDF_PATH)
    assert fresh["cantrips"] == _load()["cantrips"]


def test_default_cleric_and_wizard_cantrips_are_modeled():
    for character_class in ("cleric", "wizard"):
        cantrips, _level_one = default_spell_picks(character_class)
        assert len(cantrips) == 3
        for name in cantrips:
            assert name in MODELED_SPELL_EFFECTS


def test_guidance_adds_its_die_to_the_next_skill_check_then_ends():
    game = GameEngine(random.Random(1))
    hero = create_hero("cleric", wisdom=14)
    game.rng.randint = _queue([4, 10, 10])
    result, _ = game.resolve_action(hero, "cast Guidance", None)
    assert result.state_changed
    assert hero.concentration_effect == "guidance"
    assert hero.concentration_bonus == 4
    modifier = game.skill_modifier(hero, "Perception")
    check, _success, note = game.skill_check(hero, "Perception", 30)
    assert check.total == 10 + modifier + 4
    assert "Guidance +4" in note
    assert hero.concentration_spell == ""
    follow, _, follow_note = game.skill_check(hero, "Perception", 30)
    assert follow.total == 10 + modifier
    assert "Guidance" not in follow_note


def test_spare_the_dying_does_nothing_while_you_are_standing():
    game = GameEngine(random.Random(1))
    hero = create_hero("cleric")
    before = hero.hp
    result, _ = game.resolve_action(hero, "cast Spare the Dying", None)
    assert not result.state_changed
    assert hero.hp == before
    assert "0 hit points" in " ".join(result.events)
    assert result.spell_facts["effect"]["stabilized"] is False
    beats = [
        beat for beat in (result.resolution or {}).get("beats") or []
        if beat.get("kind") == "spell_utility"
    ]
    assert beats and beats[0]["utility_effect"] == "standing"


def test_spare_the_dying_stabilizes_at_zero_without_healing():
    game = GameEngine(random.Random(1))
    hero = create_hero("cleric")
    hero.hp = 0
    hero.death_state = "fallen"
    result, _ = game.resolve_action(hero, "cast Spare the Dying", None)
    assert result.state_changed
    assert hero.hp == 0
    assert hero.death_state == "alive"
    assert "do not regain hit points" in " ".join(result.events)
    beats = [
        beat for beat in (result.resolution or {}).get("beats") or []
        if beat.get("kind") == "spell_utility"
    ]
    assert beats and beats[0]["utility_effect"] == "stabilize"
    assert beats[0]["spell_name"] == "Spare the Dying"


def test_light_grants_advantage_on_the_next_perception_check():
    game = GameEngine(random.Random(1))
    hero = create_hero("wizard")
    assert "Light" in hero.known_spells
    result, _ = game.resolve_action(hero, "cast Light", None)
    assert result.state_changed
    assert "20-foot" in " ".join(result.events)
    beats = [
        beat for beat in (result.resolution or {}).get("beats") or []
        if beat.get("kind") == "spell_utility"
    ]
    assert beats and beats[0]["utility_effect"] == "perception"
    game.rng.randint = _queue([1, 20])
    modifier = game.skill_modifier(hero, "Perception")
    check, _success, note = game.skill_check(hero, "Perception", 30)
    assert check.total == 20 + modifier
    assert "Light" in note
    assert "light_perception_ready" not in hero.quest_flags


def test_mage_hand_grants_advantage_on_the_next_dexterity_check():
    game = GameEngine(random.Random(1))
    hero = create_hero("wizard")
    result, _ = game.resolve_action(hero, "cast Mage Hand", None)
    assert result.state_changed
    assert "30 feet" in " ".join(result.events)
    beats = [
        beat for beat in (result.resolution or {}).get("beats") or []
        if beat.get("kind") == "spell_utility"
    ]
    assert beats and beats[0]["utility_effect"] == "dexterity"
    game.rng.randint = _queue([2, 18])
    modifier = game.skill_modifier(hero, "Dexterity")
    check, _success, note = game.skill_check(hero, "Dexterity", 30)
    assert check.total == 18 + modifier
    assert "Mage Hand" in note
    assert "mage_hand_ready" not in hero.quest_flags
