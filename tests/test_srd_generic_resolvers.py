"""Generic SRD pin resolvers — monster, equipment, class, race scaffolds."""

from __future__ import annotations

import json
from pathlib import Path

from app.engine.encounters import MONSTERS
from app.engine.equipment import ARMORS, WEAPONS
from app.engine.srd_class_facts import compute_class_pin_coverage, resolve_class_facts_from_pin
from app.engine.srd_equipment_facts import (
    compute_equipment_pin_coverage,
    resolve_armor_from_pin,
    resolve_weapon_from_pin,
    weapon_is_finesse_from_pin,
)
from app.engine.srd_monster_traits import (
    compute_monster_pin_coverage,
    resolve_monster_combat_facts_from_pin,
    resolve_monster_ranged_shot_from_pin,
)
from app.engine.srd_class_facts import class_saving_throw_proficiencies_from_pin
from app.engine.srd_condition_facts import srd_condition_rules_registry_keys
from app.engine.srd_monster_traits import monster_ability_modifiers_from_pin
from app.engine.srd_race_facts import compute_race_pin_coverage, race_speed_ft_from_pin, resolve_race_facts_from_pin
from app.engine.srd_skill_facts import (
    chapter_one_bandit_camp_hooks,
    compute_skill_pin_coverage,
    skill_ability_from_layer,
)
from app.engine.srd_combat_facts import (
    chapter_one_bandit_camp_combat_hooks,
    engine_modeled_combat_action,
    pinned_rule_count,
)
from app.engine.srd_spellcasting_facts import (
    chapter_one_spellcasting_hooks,
    engine_modeled_cast_pipeline,
    pinned_rule_count as spellcasting_pinned_rule_count,
)
from app.engine.encounters import build_monster
from app.engine.srd_spell_effects import compute_srd_effect_coverage

REPO = Path(__file__).resolve().parents[1]
BANDIT_ATTACKS = REPO / "data" / "srd" / "srd51_bandit_attacks.json"


def test_bandit_pin_ranged_matches_checked_in_extract():
    pin = resolve_monster_ranged_shot_from_pin("bandit", action_name_substring="crossbow")
    assert pin is not None
    artifact = json.loads(BANDIT_ATTACKS.read_text(encoding="utf-8"))["light_crossbow"]
    for key in ("damage_dice", "damage_bonus", "attack_bonus", "normal_range_ft", "long_range_ft"):
        assert pin[key] == artifact[key]


def test_goblin_pin_melee_aligns_with_engine_template_defaults():
    facts = resolve_monster_combat_facts_from_pin("goblin")
    assert facts is not None
    assert facts.armor_class == 15
    assert facts.primary_melee is not None
    tmpl = MONSTERS["goblin"]
    assert facts.primary_melee.attack_bonus == tmpl.attack_bonus
    assert facts.primary_melee.damage_dice == tmpl.damage_dice
    assert facts.primary_melee.damage_bonus == tmpl.damage_bonus


def test_shadow_pin_lists_radiant_vulnerability_and_drain_action():
    facts = resolve_monster_combat_facts_from_pin("shadow")
    assert facts is not None
    assert "radiant" in facts.damage_vulnerabilities
    assert facts.primary_melee is not None
    assert "drain" in facts.primary_melee.name.casefold()


def test_monster_pin_coverage_counts():
    report = compute_monster_pin_coverage()
    assert report.engine_template_count == 17
    assert report.pin_row_match_count == 15
    assert report.house_without_pin == 2
    assert report.pin_with_primary_ranged >= 2


def test_longsword_weapon_facts_from_pin():
    facts = resolve_weapon_from_pin("longsword")
    assert facts is not None
    assert facts.damage_dice == "1d8"
    assert facts.damage_type == "slashing"
    assert WEAPONS["longsword"].damage == facts.damage_dice


def test_light_crossbow_pin_index_alias():
    facts = resolve_weapon_from_pin("light_crossbow")
    assert facts is not None
    assert facts.pin_index == "crossbow-light"
    assert facts.normal_range_ft == 80
    assert facts.long_range_ft == 320


def test_leather_armor_facts_from_pin():
    facts = resolve_armor_from_pin("leather_armor")
    assert facts is not None
    assert facts.base_ac == ARMORS["leather_armor"].base_ac
    assert facts.dex_bonus is True


def test_scimitar_finesse_from_pin_properties():
    assert weapon_is_finesse_from_pin("scimitar") is True


def test_equipment_pin_coverage():
    report = compute_equipment_pin_coverage()
    assert report.pin_equipment_rows >= 200
    assert report.weapons_with_pin_facts >= 12
    assert report.armors_with_pin_facts >= 4


def test_mvp_class_and_race_pin_facts():
    fighter = resolve_class_facts_from_pin("fighter")
    assert fighter is not None and fighter.hit_die == 10
    class_cov = compute_class_pin_coverage()
    assert class_cov.pin_class_count == 12
    assert class_cov.mvp_with_pin_facts == 4

    dwarf = resolve_race_facts_from_pin("dwarf")
    assert dwarf is not None
    assert any(t.name for t in dwarf.traits)
    race_cov = compute_race_pin_coverage()
    assert race_cov.pin_race_count == 9
    assert race_cov.mvp_with_pin_facts == 4


def test_mvp_class_saving_throws_come_from_pin():
    fighter = class_saving_throw_proficiencies_from_pin("fighter")
    assert fighter == ("strength", "constitution")
    wizard = class_saving_throw_proficiencies_from_pin("wizard")
    assert wizard == ("intelligence", "wisdom")
    assert "strength" not in (wizard or ())


def test_mvp_race_speed_matches_pin():
    assert race_speed_ft_from_pin("dwarf") == 25
    assert race_speed_ft_from_pin("halfling") == 25


def test_combat_layer_hooks_and_modeled_actions():
    assert pinned_rule_count() == 12
    attack = engine_modeled_combat_action("attack")
    assert attack.economy == "action"
    camp = chapter_one_bandit_camp_combat_hooks()
    assert camp.opportunity_attack_rule_key == "opportunity attacks"


def test_spellcasting_layer_hooks_and_pipeline():
    assert spellcasting_pinned_rule_count() == 9
    slot_pipe = engine_modeled_cast_pipeline("spend_spell_slot")
    assert "spell slots" in slot_pipe.srd_rule_keys
    ch1 = chapter_one_spellcasting_hooks()
    assert ch1.mvp_spellcaster_classes == ("cleric", "wizard")


def test_skill_pin_abilities_and_chapter_one_dcs():
    assert skill_ability_from_layer("Stealth") == "dexterity"
    assert skill_ability_from_layer("Persuasion") == "charisma"
    camp = chapter_one_bandit_camp_hooks()
    assert camp.stealth_dc == 13
    assert camp.social_dc == 14
    cov = compute_skill_pin_coverage()
    assert cov.pin_skill_count == 18
    assert cov.engine_with_pin_abilities == 18


def test_monster_saving_throws_use_pin_ability_mods():
    goblin = build_monster(target="goblin")
    mods = monster_ability_modifiers_from_pin("goblin")
    assert mods is not None
    assert goblin.saving_throws["dexterity"] == mods["dexterity"]
    assert goblin.saving_throws["wisdom"] == mods["wisdom"]


def test_srd_condition_rules_keys_are_pin_backed():
    keys = srd_condition_rules_registry_keys()
    assert "poisoned" in keys
    assert "frightened" in keys


def test_spell_generic_resolver_still_covers_pin_subset():
    report = compute_srd_effect_coverage()
    assert report.spell_count == 319
    assert report.generic_combat_only >= 55
    assert report.engine_modeled_in_registry == 34
    assert report.manual_override_only == 0