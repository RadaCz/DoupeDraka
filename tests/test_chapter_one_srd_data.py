"""Chapter One P0 SRD data catalog (vertical slice #2) — keys only, no moral flow."""

from __future__ import annotations

from app.engine.class_features import (
    CLASS_POWER_ACTION_SECOND_WIND,
    P0_CLASS_POWER_ACTION_KEYS,
    SECOND_WIND_RESOURCE_ID,
)
from app.engine.chapter_one_srd_data import (
    CHAPTER_ONE_P1_EXTENSION_MAP_ENTITY_IDS,
    CHAPTER_ONE_P1_MODELED_SPELL_KEYS,
    CHAPTER_ONE_P1_SPINE_MONSTER_KEYS,
    BANDIT_CAMP_SOCIAL_DC,
    BANDIT_CAMP_SOCIAL_SKILL_KEYS,
    BANDIT_CAMP_STEALTH_DC,
    BANDIT_CAMP_STEALTH_SKILL_KEY,
    BANDIT_SHRINE_EVIDENCE_FLAG,
    CHAPTER_ONE_BANDIT_CAPTAIN_MONSTER_KEYS,
    CHAPTER_ONE_BANDIT_MONSTER_KEYS,
    CHAPTER_ONE_BANDIT_REFUSE_POTION_SURCHARGE_GP,
    CHAPTER_ONE_HEALING_POTION_ECONOMY,
    CHAPTER_ONE_HEALING_POTION_SURCHARGE_CATALOG,
    CHAPTER_ONE_MVP_CLASS_KEYS,
    CHAPTER_ONE_P0_EXTENSION_MAP_ENTITY_IDS,
    CHAPTER_ONE_P0_MVP_CLASS_ENTITY_IDS,
    FLAG_MC_BANDIT_OWED,
    FLAG_MC_REFUSED_BANDIT,
    HEALING_POTION_ITEM_KEY,
    MORAL_WOUNDED_BANDIT_AFTERMATH_FLAGS,
    MORAL_WOUNDED_BANDIT_OUTCOME_FLAGS,
    MORAL_WOUNDED_BANDIT_PREFIX,
    MORAL_WOUNDED_BANDIT_PREFIX_FLAGS,
    MORAL_WOUNDED_BANDIT_QUEST_FLAG_KEYS,
    MORAL_WOUNDED_BANDIT_SEEN_FLAG,
    chapter_one_mvp_class_playable,
    chapter_one_p0_monsters_registered,
    chapter_one_p1_modeled_spells_registered,
    chapter_one_p1_spine_monsters_in_location_pools,
    chapter_one_p1_spine_monsters_registered,
    CHAPTER_ONE_P0_CLASS_POWER_ACTION_KEYS,
    CHAPTER_ONE_P0_FULL_CASTER_L1_SLOTS,
    CHAPTER_ONE_P0_SPELLCASTING_CLASS_KEYS,
    SECOND_WIND_AVAILABILITY_FIELD,
    SECOND_WIND_FEATURE_RESOURCE_ID,
    USE_SECOND_WIND_ACTION_KEY,
    chapter_one_p0_summary,
    chapter_one_player_facing_spells_registered,
    chapter_one_p1_class_features_wired,
    chapter_one_srd_item4_closure_ready,
    chapter_one_srd_scoped_closure_ready,
    chapter_one_srd_tranche_layers_ready,
    CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS,
    CHAPTER_ONE_P1_CLASS_FEATURE_ENTITY_IDS,
    CHAPTER_ONE_P2_SCENE_MODELED_SPELL_KEYS,
    CHAPTER_ONE_SRD_ITEM4_CLOSURE_ENTITY_IDS,
    is_bandit_camp_social_skill,
    is_moral_wounded_bandit_quest_flag,
    normalize_chapter_one_mvp_class_key,
)
from app.engine.tools import spell_library
from app.engine.economy_balance import (
    ALTAR_COIN_HEAT_SURCHARGE_GP,
    BANDIT_OWED_POTION_SURCHARGE_GP,
    FLAG_MC_BANDIT_OWED as ECON_FLAG_MC_BANDIT_OWED,
    HEALING_POTION_PRICE_GP,
    MARKET_BRASS_RUMOR_SURCHARGE_GP,
    VAULT_ABANDON_HEAT_SURCHARGE_GP,
)
from app.engine.encounters import (
    BANDIT_CAPTAIN_TEMPLATE_KEYS,
    CHAPTER_ONE_P0_BANDIT_MONSTER_KEYS,
    MONSTERS,
)
from app.engine.moral_choices import MORAL_CHOICES
from app.engine.ruleset_v1 import MVP_CLASSES
from app.engine.shop import SHOP_LISTINGS
from app.engine.skill_challenges import FLAG_EVIDENCE, SOCIAL_DC, STEALTH_DC
from app.engine.spells import (
    MODELED_SPELL_EFFECTS,
    P0_CHAPTER_ONE_FULL_CASTER_L1_SLOTS,
    P0_CHAPTER_ONE_SPELLCASTING_CLASSES,
    spell_slot_progression,
)
from app.engine.feature_resources import SHORT_REST_EXHAUSTIBLE_FEATURES
from app.engine.locations import LOCATIONS


def test_p0_extension_map_authority_rows():
    assert CHAPTER_ONE_P0_MVP_CLASS_ENTITY_IDS == CHAPTER_ONE_MVP_CLASS_KEYS
    assert CHAPTER_ONE_P0_MVP_CLASS_ENTITY_IDS == frozenset({"fighter", "rogue", "cleric", "wizard"})
    assert CHAPTER_ONE_BANDIT_MONSTER_KEYS == CHAPTER_ONE_P0_BANDIT_MONSTER_KEYS
    for key in CHAPTER_ONE_P0_EXTENSION_MAP_ENTITY_IDS:
        if key in CHAPTER_ONE_BANDIT_MONSTER_KEYS:
            assert key in MONSTERS
    assert USE_SECOND_WIND_ACTION_KEY in CHAPTER_ONE_P0_EXTENSION_MAP_ENTITY_IDS
    assert HEALING_POTION_ITEM_KEY in CHAPTER_ONE_P0_EXTENSION_MAP_ENTITY_IDS
    assert BANDIT_SHRINE_EVIDENCE_FLAG in CHAPTER_ONE_P0_EXTENSION_MAP_ENTITY_IDS
    assert "spell_slots_cast_path" in CHAPTER_ONE_P0_EXTENSION_MAP_ENTITY_IDS
    assert "healing_potion_economy" in CHAPTER_ONE_P0_EXTENSION_MAP_ENTITY_IDS
    assert "moral_wounded_bandit_catalog" in CHAPTER_ONE_P0_EXTENSION_MAP_ENTITY_IDS
    bandit_moral = next(c for c in MORAL_CHOICES if c.flag_key == MORAL_WOUNDED_BANDIT_SEEN_FLAG)
    assert bandit_moral.accept_flag in MORAL_WOUNDED_BANDIT_OUTCOME_FLAGS
    assert bandit_moral.decline_flag in MORAL_WOUNDED_BANDIT_OUTCOME_FLAGS
    potion_listing = next(row for row in SHOP_LISTINGS if row.key == HEALING_POTION_ITEM_KEY)
    assert potion_listing.price_gp == CHAPTER_ONE_HEALING_POTION_ECONOMY["base_price_gp"]


def test_p0_class_power_and_spell_slot_catalog():
    assert USE_SECOND_WIND_ACTION_KEY == "use_second_wind"
    assert CHAPTER_ONE_P0_CLASS_POWER_ACTION_KEYS == frozenset({USE_SECOND_WIND_ACTION_KEY})
    assert CLASS_POWER_ACTION_SECOND_WIND == USE_SECOND_WIND_ACTION_KEY
    assert P0_CLASS_POWER_ACTION_KEYS == CHAPTER_ONE_P0_CLASS_POWER_ACTION_KEYS
    assert SECOND_WIND_RESOURCE_ID == SECOND_WIND_FEATURE_RESOURCE_ID == "second_wind"
    assert SECOND_WIND_AVAILABILITY_FIELD == "second_wind_available"
    sw_spec = next(s for s in SHORT_REST_EXHAUSTIBLE_FEATURES if s.feature_id == "second_wind")
    assert sw_spec.state_field == SECOND_WIND_AVAILABILITY_FIELD
    assert CHAPTER_ONE_P0_SPELLCASTING_CLASS_KEYS == frozenset({"cleric", "wizard"})
    assert P0_CHAPTER_ONE_SPELLCASTING_CLASSES == CHAPTER_ONE_P0_SPELLCASTING_CLASS_KEYS
    assert CHAPTER_ONE_P0_FULL_CASTER_L1_SLOTS == {1: 2}
    assert P0_CHAPTER_ONE_FULL_CASTER_L1_SLOTS == CHAPTER_ONE_P0_FULL_CASTER_L1_SLOTS
    for cls in CHAPTER_ONE_P0_SPELLCASTING_CLASS_KEYS:
        assert spell_slot_progression(cls, 1) == CHAPTER_ONE_P0_FULL_CASTER_L1_SLOTS


def test_skill_challenges_imports_p0_dcs_and_evidence_flag():
    assert STEALTH_DC == BANDIT_CAMP_STEALTH_DC
    assert SOCIAL_DC == BANDIT_CAMP_SOCIAL_DC
    assert FLAG_EVIDENCE == BANDIT_SHRINE_EVIDENCE_FLAG


def test_mvp_class_keys_match_ruleset_v1():
    assert CHAPTER_ONE_MVP_CLASS_KEYS == MVP_CLASSES
    assert CHAPTER_ONE_MVP_CLASS_KEYS == frozenset({"fighter", "rogue", "cleric", "wizard"})
    for key in ("Fighter", " ROGUE ", "wizard"):
        assert chapter_one_mvp_class_playable(normalize_chapter_one_mvp_class_key(key)) == (
            normalize_chapter_one_mvp_class_key(key) in MVP_CLASSES
        )
    assert not chapter_one_mvp_class_playable("barbarian")


def test_p1_spine_monsters_and_spells_extension_map_anchors():
    assert chapter_one_p1_spine_monsters_registered()
    assert chapter_one_p1_spine_monsters_in_location_pools()
    assert chapter_one_p1_modeled_spells_registered()
    for key in CHAPTER_ONE_P1_SPINE_MONSTER_KEYS:
        assert key in MONSTERS
    for spell in CHAPTER_ONE_P1_MODELED_SPELL_KEYS:
        assert spell in MODELED_SPELL_EFFECTS
    pooled: set[str] = set()
    for location in LOCATIONS.values():
        pooled.update(location.encounter_pool)
    assert CHAPTER_ONE_P1_SPINE_MONSTER_KEYS <= pooled
    assert "bell_warden" in CHAPTER_ONE_P1_EXTENSION_MAP_ENTITY_IDS
    assert "fire_bolt" in CHAPTER_ONE_P1_EXTENSION_MAP_ENTITY_IDS
    summary = chapter_one_p0_summary()
    assert set(summary["p1_spine_monsters"]) == set(CHAPTER_ONE_P1_SPINE_MONSTER_KEYS)
    assert set(summary["p1_modeled_spells"]) == set(CHAPTER_ONE_P1_MODELED_SPELL_KEYS)


def test_bandit_monsters_registered_and_dc_centralized():
    assert chapter_one_p0_monsters_registered()
    assert CHAPTER_ONE_BANDIT_MONSTER_KEYS == frozenset(
        {"bandit", "bandit_captain", "bandit_captain_alerted"}
    )
    assert CHAPTER_ONE_BANDIT_CAPTAIN_MONSTER_KEYS == BANDIT_CAPTAIN_TEMPLATE_KEYS
    assert BANDIT_CAMP_STEALTH_DC == 13
    assert BANDIT_CAMP_SOCIAL_DC == 14
    assert BANDIT_CAMP_STEALTH_SKILL_KEY == "Stealth"
    assert BANDIT_CAMP_SOCIAL_SKILL_KEYS == ("Persuasion", "Deception", "Intimidation")
    for skill in BANDIT_CAMP_SOCIAL_SKILL_KEYS:
        assert is_bandit_camp_social_skill(skill)
    assert not is_bandit_camp_social_skill("Stealth")


def test_healing_potion_and_moral_flag_catalog():
    eco = CHAPTER_ONE_HEALING_POTION_ECONOMY
    assert HEALING_POTION_ITEM_KEY == "healing_potion"
    assert eco["base_price_gp"] == HEALING_POTION_PRICE_GP
    assert eco["owed_flag"] == FLAG_MC_BANDIT_OWED == ECON_FLAG_MC_BANDIT_OWED == "mc_bandit_owed"
    assert eco["owed_surcharge_gp"] == BANDIT_OWED_POTION_SURCHARGE_GP
    assert eco["refuse_surcharge_gp"] == CHAPTER_ONE_BANDIT_REFUSE_POTION_SURCHARGE_GP
    assert len(CHAPTER_ONE_HEALING_POTION_SURCHARGE_CATALOG) == 5
    surcharge_by_id = {row["id"]: row for row in CHAPTER_ONE_HEALING_POTION_SURCHARGE_CATALOG}
    assert surcharge_by_id["bandit_owed"]["gp"] == BANDIT_OWED_POTION_SURCHARGE_GP
    assert surcharge_by_id["bandit_refuse_heat"]["when_flag"] == FLAG_MC_REFUSED_BANDIT
    assert surcharge_by_id["altar_coin_heat"]["gp"] == ALTAR_COIN_HEAT_SURCHARGE_GP
    assert surcharge_by_id["vault_abandon_heat"]["gp"] == VAULT_ABANDON_HEAT_SURCHARGE_GP
    assert surcharge_by_id["market_brass_rumor_heat"]["gp"] == MARKET_BRASS_RUMOR_SURCHARGE_GP
    assert MORAL_WOUNDED_BANDIT_SEEN_FLAG == "mc_wounded_bandit_seen"
    assert MORAL_WOUNDED_BANDIT_SEEN_FLAG.startswith(MORAL_WOUNDED_BANDIT_PREFIX)
    assert MORAL_WOUNDED_BANDIT_PREFIX_FLAGS == frozenset({MORAL_WOUNDED_BANDIT_SEEN_FLAG})
    assert MORAL_WOUNDED_BANDIT_OUTCOME_FLAGS == frozenset(
        {"mc_helped_bandit", "mc_refused_bandit"}
    )
    assert "mc_bandit_refuse_iou_collected" in MORAL_WOUNDED_BANDIT_AFTERMATH_FLAGS
    assert is_moral_wounded_bandit_quest_flag(MORAL_WOUNDED_BANDIT_SEEN_FLAG)
    assert is_moral_wounded_bandit_quest_flag("mc_bandit_slip_pressed")
    assert not is_moral_wounded_bandit_quest_flag("mc_altar_seen")
    assert BANDIT_SHRINE_EVIDENCE_FLAG == "bandit_shrine_evidence"
    summary = chapter_one_p0_summary()
    assert summary["bandit_camp_stealth_dc"] == 13
    assert set(summary["mvp_classes"]) == set(MVP_CLASSES)
    assert summary["healing_potion_surcharge_ids"] == [
        "bandit_owed",
        "bandit_refuse_heat",
        "altar_coin_heat",
        "vault_abandon_heat",
        "market_brass_rumor_heat",
    ]
    assert summary["moral_wounded_bandit_all_flags"] == sorted(MORAL_WOUNDED_BANDIT_QUEST_FLAG_KEYS)
    assert summary["p0_class_power_action_keys"] == ["use_second_wind"]
    assert summary["p0_spellcasting_classes"] == ["cleric", "wizard"]
    assert summary["p0_full_caster_l1_slots"] == {1: 2}
    assert set(summary["p0_extension_map_entity_ids"]) == set(CHAPTER_ONE_P0_EXTENSION_MAP_ENTITY_IDS)


def test_chapter_one_srd_item4_closure_gate():
    """MERGED queue item 4 — scoped Ch1 SRD (4 classes, spine monsters/spells, class features)."""
    assert chapter_one_p1_class_features_wired()
    assert chapter_one_player_facing_spells_registered()
    assert chapter_one_srd_item4_closure_ready()
    assert CHAPTER_ONE_P1_CLASS_FEATURE_ENTITY_IDS <= CHAPTER_ONE_SRD_ITEM4_CLOSURE_ENTITY_IDS
    for spell in CHAPTER_ONE_P2_SCENE_MODELED_SPELL_KEYS:
        assert spell in CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS
    summary = chapter_one_p0_summary()
    assert summary["srd_item4_closure_ready"] is True
    library = {row["name"]: row for row in spell_library()}
    for name in CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS:
        assert library[name]["effect_modeled"] is True, f"{name} must be player-honest in spell_library"


def test_chapter_one_srd_scoped_closure_gate():
    """EXECUTION_SEQUENCE row 10 — Ch1 SRD surface after tranches damage→spells."""
    assert chapter_one_srd_tranche_layers_ready()
    assert chapter_one_srd_scoped_closure_ready()
    summary = chapter_one_p0_summary()
    assert summary["srd_tranche_layers_ready"] is True
    assert summary["srd_scoped_closure_ready"] is True

    from tools.validate_srd_hook_graph import validate_hook_foreign_keys

    assert validate_hook_foreign_keys() == []