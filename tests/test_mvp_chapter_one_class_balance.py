"""Chapter One L1 balance for MVP four classes (standard array + default kit)."""

from __future__ import annotations

import random

from app.engine.character_creation import WIZARD_DEFAULT_CANTRIPS, default_creation_choices
from app.engine.service import GameEngine
from app.engine.spells import MODELED_SPELL_EFFECTS

MVP = ("fighter", "rogue", "cleric", "wizard")


def _default_hero(character_class: str):
    return GameEngine(random.Random(7)).create_character(1, "Hero", "human", character_class)


def test_mvp_four_default_l1_survivability_band():
    """Documented Chapter One tuning targets (2026-12-06 owner mandate)."""
    fighter = _default_hero("fighter")
    rogue = _default_hero("rogue")
    cleric = _default_hero("cleric")
    wizard = _default_hero("wizard")

    assert fighter.max_hp == 12
    assert rogue.max_hp == 10
    assert cleric.max_hp == 10
    assert wizard.max_hp == 10  # was 8 before MVP_CHAPTER_ONE_L1_HP_BONUS +2

    assert fighter.armor_class == 18  # chain 16 + shield 2; was 19 with Defense style
    assert rogue.armor_class == 14
    assert cleric.armor_class == 18
    assert wizard.armor_class == 12


def test_fighter_default_fighting_style_is_dueling_not_defense():
    assert default_creation_choices("fighter").fighting_style == "dueling"


def test_wizard_defaults_include_fire_bolt_cantrip_for_ranged_cellar():
    wizard = _default_hero("wizard")
    cantrips = {s for s in wizard.known_spells if s in WIZARD_DEFAULT_CANTRIPS}
    assert "Fire Bolt" in cantrips
    assert "Fire Bolt" in MODELED_SPELL_EFFECTS