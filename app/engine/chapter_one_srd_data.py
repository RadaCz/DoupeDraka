"""Chapter One P0 SRD spine — declarative keys only (vertical slice #2).

Maps ENGINE_EXTENSION_MAP P0 rows onto engine constants. Does not resolve mechanics;
authoritative behavior stays in encounters, skill_challenges, economy_balance, moral_choices.
"""

from __future__ import annotations

from typing import Mapping

from . import economy_balance as _economy_balance
from .economy_balance import (
    ALTAR_COIN_HEAT_SURCHARGE_GP,
    BANDIT_OWED_POTION_SURCHARGE_GP,
    HEALING_POTION_PRICE_GP,
    HEALING_POTION_SELLBACK_GP,
    MARKET_BRASS_RUMOR_SURCHARGE_GP,
    VAULT_ABANDON_HEAT_SURCHARGE_GP,
)
from .srd_chapter_one_facts import (
    BANDIT_CAMP_SOCIAL_DC,
    BANDIT_CAMP_SOCIAL_SKILL_KEYS,
    BANDIT_CAMP_STEALTH_DC,
    BANDIT_CAMP_STEALTH_SKILL_KEY,
    BANDIT_SHRINE_EVIDENCE_FLAG,
    CHAPTER_ONE_BANDIT_CAMP_LOCATION,
    CHAPTER_ONE_BANDIT_CAPTAIN_COMBAT,
    FLAG_BANDIT_CAMP_ALERTED,
    FLAG_BANDIT_CAPTAIN_STASH_LOOTED,
    FLAG_BANDIT_SOCIAL_CHALLENGE_DONE,
    FLAG_BANDIT_STEALTH_CHALLENGE_DONE,
    FLAG_BELL_MARKET_RUMOR,
    FLAG_BELL_QUEST_ACCEPTED,
    FLAG_CHAPTER_ONE_COMPLETE,
    FLAG_MC_ABANDONED_PRISONER,
    FLAG_MC_ALTAR_COINS_WASHED,
    FLAG_MC_BANDIT_OWED,
    FLAG_MC_BANDIT_REFUSE_IOU_COLLECTED,
    FLAG_MC_HELPED_BANDIT,
    FLAG_MC_REFUSED_BANDIT,
    FLAG_MC_TOOK_ALTAR_GOLD,
    HEALING_POTION_ITEM_KEY,
    chapter_one_hooks_artifact,
)

# Catalog metadata for bandit refuse-path potion heat; economy_balance may export the same name later.
CHAPTER_ONE_BANDIT_REFUSE_POTION_SURCHARGE_GP = getattr(
    _economy_balance,
    "BANDIT_REFUSE_POTION_SURCHARGE_GP",
    5,
)
from .ruleset_v1 import MVP_CLASSES, class_mvp_playable

# --- MVP classes (4/12 SRD; full creation support in ruleset_v1) ---
CHAPTER_ONE_MVP_CLASS_KEYS: frozenset[str] = MVP_CLASSES

# --- Bandit camp monsters (encounters.MONSTERS templates) ---
CHAPTER_ONE_BANDIT_MONSTER_KEYS: frozenset[str] = frozenset(
    chapter_one_hooks_artifact()["p0_bandit_monsters"]
)
CHAPTER_ONE_BANDIT_CAPTAIN_MONSTER_KEYS: frozenset[str] = frozenset(
    k for k in CHAPTER_ONE_BANDIT_MONSTER_KEYS if k != "bandit"
)

CHAPTER_ONE_HEALING_POTION_SURCHARGE_CATALOG: tuple[Mapping[str, object], ...] = (
    {
        "id": "bandit_owed",
        "gp": BANDIT_OWED_POTION_SURCHARGE_GP,
        "when_flag": FLAG_MC_BANDIT_OWED,
        "unless_flag": FLAG_CHAPTER_ONE_COMPLETE,
    },
    {
        "id": "bandit_refuse_heat",
        "gp": CHAPTER_ONE_BANDIT_REFUSE_POTION_SURCHARGE_GP,
        "when_flag": FLAG_MC_REFUSED_BANDIT,
        "unless_flags": (
            FLAG_MC_BANDIT_REFUSE_IOU_COLLECTED,
            FLAG_MC_HELPED_BANDIT,
            FLAG_CHAPTER_ONE_COMPLETE,
        ),
    },
    {
        "id": "altar_coin_heat",
        "gp": ALTAR_COIN_HEAT_SURCHARGE_GP,
        "when_flag": FLAG_MC_TOOK_ALTAR_GOLD,
        "unless_flags": (FLAG_MC_ALTAR_COINS_WASHED, FLAG_CHAPTER_ONE_COMPLETE),
    },
    {
        "id": "vault_abandon_heat",
        "gp": VAULT_ABANDON_HEAT_SURCHARGE_GP,
        "when_flag": FLAG_MC_ABANDONED_PRISONER,
        "unless_flag": FLAG_CHAPTER_ONE_COMPLETE,
    },
    {
        "id": "market_brass_rumor_heat",
        "gp": MARKET_BRASS_RUMOR_SURCHARGE_GP,
        "when_flag": FLAG_BELL_MARKET_RUMOR,
        "unless_flags": (FLAG_BELL_QUEST_ACCEPTED, FLAG_CHAPTER_ONE_COMPLETE),
    },
)

CHAPTER_ONE_HEALING_POTION_ECONOMY: dict[str, object] = {
    "base_price_gp": HEALING_POTION_PRICE_GP,
    "sellback_gp": HEALING_POTION_SELLBACK_GP,
    "owed_flag": FLAG_MC_BANDIT_OWED,
    "owed_surcharge_gp": BANDIT_OWED_POTION_SURCHARGE_GP,
    "refuse_surcharge_gp": CHAPTER_ONE_BANDIT_REFUSE_POTION_SURCHARGE_GP,
    "surcharge_catalog": CHAPTER_ONE_HEALING_POTION_SURCHARGE_CATALOG,
}

# --- Wounded bandit moral catalog flags (narrative hook; not a MONSTERS entry) ---
MORAL_WOUNDED_BANDIT_SEEN_FLAG = "mc_wounded_bandit_seen"
MORAL_WOUNDED_BANDIT_PREFIX = "mc_wounded_bandit_"
MORAL_WOUNDED_BANDIT_PREFIX_FLAGS: frozenset[str] = frozenset({MORAL_WOUNDED_BANDIT_SEEN_FLAG})
MORAL_WOUNDED_BANDIT_OUTCOME_FLAGS: frozenset[str] = frozenset(
    {
        FLAG_MC_HELPED_BANDIT,
        FLAG_MC_REFUSED_BANDIT,
    }
)
MORAL_WOUNDED_BANDIT_AFTERMATH_FLAGS: frozenset[str] = frozenset(
    {
        "mc_bandit_runner_cache_found",
        "mc_bandit_slip_pressed",
        "mc_bandit_refuse_scrap_taken",
        FLAG_MC_BANDIT_REFUSE_IOU_COLLECTED,
        FLAG_MC_BANDIT_OWED,
    }
)
MORAL_WOUNDED_BANDIT_QUEST_FLAG_KEYS: frozenset[str] = frozenset(
    {
        MORAL_WOUNDED_BANDIT_SEEN_FLAG,
        *MORAL_WOUNDED_BANDIT_OUTCOME_FLAGS,
        *MORAL_WOUNDED_BANDIT_AFTERMATH_FLAGS,
    }
)

# --- P0 class powers (GameEngine action keys; mechanics in class_features.py) ---
USE_SECOND_WIND_ACTION_KEY = "use_second_wind"
CHAPTER_ONE_P0_CLASS_POWER_ACTION_KEYS: frozenset[str] = frozenset({USE_SECOND_WIND_ACTION_KEY})
SECOND_WIND_FEATURE_RESOURCE_ID = "second_wind"
SECOND_WIND_AVAILABILITY_FIELD = "second_wind_available"

# --- P0 spell-slot cast path (Cleric / Wizard primary finish on spine) ---
CHAPTER_ONE_P0_SPELLCASTING_CLASS_KEYS: frozenset[str] = frozenset({"cleric", "wizard"})
# Full-caster L1 table row (matches spells._full_caster_slots index 0 — data pin only).
CHAPTER_ONE_P0_FULL_CASTER_L1_SLOTS: dict[int, int] = {1: 2}

# ENGINE_EXTENSION_MAP.md P0 rows — entity ids for audit/tests (no mechanics).
CHAPTER_ONE_P0_MVP_CLASS_ENTITY_IDS: frozenset[str] = frozenset(
    {"fighter", "rogue", "cleric", "wizard"}
)
CHAPTER_ONE_P0_EXTENSION_MAP_ENTITY_IDS: frozenset[str] = frozenset(
    {
        *CHAPTER_ONE_P0_MVP_CLASS_ENTITY_IDS,
        USE_SECOND_WIND_ACTION_KEY,
        "spell_slots_cast_path",
        *CHAPTER_ONE_BANDIT_MONSTER_KEYS,
        BANDIT_CAMP_STEALTH_SKILL_KEY.casefold(),
        "bandit_camp_social_skills",
        HEALING_POTION_ITEM_KEY,
        "healing_potion_economy",
        FLAG_MC_BANDIT_OWED,
        "moral_wounded_bandit_catalog",
        BANDIT_SHRINE_EVIDENCE_FLAG,
    }
)

# ENGINE_EXTENSION_MAP.md P1 spine monsters (journey pools + Bell Warden finale).
CHAPTER_ONE_P1_SPINE_MONSTER_KEYS: frozenset[str] = frozenset(
    {
        "shadow",
        "ghoul",
        "skeleton",
        "bell_warden",
        "goblin",
        "kobold",
        "wolf",
        "hobgoblin",
        "orc",
        "dire_wolf",
    }
)

# P1 MODELED spells on primary class finish / spine paths (spell names as in spells.py).
CHAPTER_ONE_P1_MODELED_SPELL_KEYS: frozenset[str] = frozenset(
    {
        "Fire Bolt",
        "Magic Missile",
        "Shield",
        "Mage Armor",
        "Sacred Flame",
        "Bless",
        "Healing Word",
        "Cure Wounds",
    }
)

CHAPTER_ONE_P1_EXTENSION_MAP_ENTITY_IDS: frozenset[str] = frozenset(
    {
        *CHAPTER_ONE_P1_SPINE_MONSTER_KEYS,
        *{spell.casefold().replace(" ", "_") for spell in CHAPTER_ONE_P1_MODELED_SPELL_KEYS},
    }
)

# P1 class features on Chapter One primary finish paths (ENGINE_EXTENSION_MAP § P1).
CHAPTER_ONE_P1_CLASS_FEATURE_ENTITY_IDS: frozenset[str] = frozenset(
    {
        "use_action_surge",
        "sneak_attack",
        "combat_hide",
        "cunning_action",
        "channel_divinity_turn_undead",
        "channel_divinity_preserve_life",
        "use_arcane_recovery",
        "fighting_style_dueling",
    }
)

# P2 utility / swap spells modeled for Ch1 scenes (creation + dedicated e2e).
CHAPTER_ONE_P2_SCENE_MODELED_SPELL_KEYS: frozenset[str] = frozenset(
    {
        "Inflict Wounds",
        "Sleep",
        "Ray of Frost",
        "Light",
        "Guidance",
        "Spare the Dying",
        "Guiding Bolt",
        "Thunderwave",
    }
)

CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS: frozenset[str] = (
    CHAPTER_ONE_P1_MODELED_SPELL_KEYS | CHAPTER_ONE_P2_SCENE_MODELED_SPELL_KEYS
)

CHAPTER_ONE_MVP_RACE_KEYS: frozenset[str] = frozenset({"human", "elf", "dwarf", "halfling"})

CHAPTER_ONE_SRD_ITEM4_CLOSURE_ENTITY_IDS: frozenset[str] = frozenset(
    {
        *CHAPTER_ONE_P0_EXTENSION_MAP_ENTITY_IDS,
        *CHAPTER_ONE_P1_EXTENSION_MAP_ENTITY_IDS,
        *CHAPTER_ONE_P1_CLASS_FEATURE_ENTITY_IDS,
        *{f"race_{race}" for race in CHAPTER_ONE_MVP_RACE_KEYS},
    }
)


def chapter_one_mvp_class_playable(key: str) -> bool:
    """True when the class key is one of the four Chapter One MVP playables."""
    return class_mvp_playable(key)


def normalize_chapter_one_mvp_class_key(key: str) -> str:
    """Lowercase strip for catalog comparisons (creation still uses ruleset_v1 validate)."""
    return key.strip().casefold()


def is_bandit_camp_social_skill(skill: str) -> bool:
    return skill in BANDIT_CAMP_SOCIAL_SKILL_KEYS


def is_moral_wounded_bandit_quest_flag(flag_key: str) -> bool:
    return flag_key in MORAL_WOUNDED_BANDIT_QUEST_FLAG_KEYS


def chapter_one_p0_monsters_registered() -> bool:
    """All P0 bandit templates exist in encounters.MONSTERS."""
    from .encounters import MONSTERS

    return all(key in MONSTERS for key in CHAPTER_ONE_BANDIT_MONSTER_KEYS)


def chapter_one_p1_spine_monsters_registered() -> bool:
    """P1 spine templates exist in encounters.MONSTERS."""
    from .encounters import MONSTERS

    return all(key in MONSTERS for key in CHAPTER_ONE_P1_SPINE_MONSTER_KEYS)


def chapter_one_p1_spine_monsters_in_location_pools() -> bool:
    """Each P1 spine monster appears in at least one Chapter One location pool."""
    from .locations import LOCATIONS

    pooled: set[str] = set()
    for location in LOCATIONS.values():
        pooled.update(location.encounter_pool)
    return CHAPTER_ONE_P1_SPINE_MONSTER_KEYS <= pooled


def chapter_one_p1_modeled_spells_registered() -> bool:
    """P1 spine spells are present in MODELED_SPELL_EFFECTS."""
    from .spells import MODELED_SPELL_EFFECTS

    return all(name in MODELED_SPELL_EFFECTS for name in CHAPTER_ONE_P1_MODELED_SPELL_KEYS)


def chapter_one_player_facing_spells_registered() -> bool:
    """All Chapter One player-facing modeled spell keys resolve in MODELED_SPELL_EFFECTS."""
    from .spells import MODELED_SPELL_EFFECTS

    return all(name in MODELED_SPELL_EFFECTS for name in CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS)


def chapter_one_p1_class_features_wired() -> bool:
    """P1 class feature hooks exist on the engine (no parallel action engine)."""
    from . import class_features as cf

    return all(
        callable(getattr(cf, name, None))
        for name in (
            "use_action_surge",
            "apply_sneak_attack",
            "try_hide_in_combat",
            "use_cunning_dash",
            "use_turn_undead",
            "use_preserve_life",
            "use_arcane_recovery",
            "dueling_style_damage_bonus",
        )
    )


def chapter_one_mvp_races_playable() -> bool:
    from .ruleset_v1 import MVP_RACES

    return CHAPTER_ONE_MVP_RACE_KEYS == MVP_RACES


def chapter_one_mvp_classes_tranche_aligned() -> bool:
    """Tranches 5 + chapter_one hooks — four MVP classes are the sole Ch1 playables."""
    from . import srd_class_facts

    hooks = frozenset(chapter_one_hooks_artifact().get("mvp_classes") or [])
    layer = frozenset(srd_class_facts.chapter_one_mvp_classes())
    return hooks == CHAPTER_ONE_MVP_CLASS_KEYS == layer


def chapter_one_mvp_races_tranche_aligned() -> bool:
    """Tranches 6 + chapter_one hooks — four MVP races are the sole Ch1 playables."""
    from . import srd_race_facts

    hooks = frozenset(chapter_one_hooks_artifact().get("mvp_races") or [])
    layer = frozenset(srd_race_facts.chapter_one_mvp_races())
    return hooks == CHAPTER_ONE_MVP_RACE_KEYS == layer


def chapter_one_player_facing_spell_layer_aligned() -> bool:
    """Tranche 10 spell layer pins match Ch1 player-facing modeled spell keys."""
    from . import srd_spell_layer_facts

    expected = CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS
    if srd_spell_layer_facts.chapter_one_spell_count() != len(expected):
        return False
    spine = frozenset(
        r.engine_spell_name
        for r in srd_spell_layer_facts.spells_for_journey_hook("chapter_one_spine")
    )
    scene = frozenset(
        r.engine_spell_name
        for r in srd_spell_layer_facts.spells_for_journey_hook("chapter_one_scene")
    )
    if spine != CHAPTER_ONE_P1_MODELED_SPELL_KEYS:
        return False
    if scene != CHAPTER_ONE_P2_SCENE_MODELED_SPELL_KEYS:
        return False
    for name in expected:
        rec = srd_spell_layer_facts.spell_layer_record(name)
        if not rec.effect_modeled or rec.engine_spell_name != name:
            return False
    return True


def chapter_one_srd_tranche_layers_ready() -> bool:
    """EXECUTION_SEQUENCE row 10 — SRD tranches 2–10 aligned to Ch1 hooks (no bulk pin)."""
    return (
        chapter_one_mvp_classes_tranche_aligned()
        and chapter_one_mvp_races_tranche_aligned()
        and chapter_one_player_facing_spell_layer_aligned()
    )


def chapter_one_srd_item4_closure_ready() -> bool:
    """MERGED item 4 gate — P0+P1 spine + player-facing spells + class features (no bulk pin)."""
    return (
        chapter_one_p0_monsters_registered()
        and chapter_one_p1_spine_monsters_registered()
        and chapter_one_p1_spine_monsters_in_location_pools()
        and chapter_one_p1_modeled_spells_registered()
        and chapter_one_player_facing_spells_registered()
        and chapter_one_p1_class_features_wired()
        and chapter_one_mvp_races_playable()
    )


def chapter_one_srd_scoped_closure_ready() -> bool:
    """Final Ch1 SRD surface after tranches damage→spells (row 10 + MERGED item 4)."""
    return chapter_one_srd_item4_closure_ready() and chapter_one_srd_tranche_layers_ready()


def chapter_one_p0_summary() -> dict:
    """Read-only inventory for tests, director hints, and extension map audits."""
    return {
        "mvp_classes": sorted(CHAPTER_ONE_MVP_CLASS_KEYS),
        "bandit_monsters": sorted(CHAPTER_ONE_BANDIT_MONSTER_KEYS),
        "bandit_captain_monsters": sorted(CHAPTER_ONE_BANDIT_CAPTAIN_MONSTER_KEYS),
        "bandit_camp_stealth_dc": BANDIT_CAMP_STEALTH_DC,
        "bandit_camp_stealth_skill": BANDIT_CAMP_STEALTH_SKILL_KEY,
        "bandit_camp_social_dc": BANDIT_CAMP_SOCIAL_DC,
        "bandit_camp_social_skills": list(BANDIT_CAMP_SOCIAL_SKILL_KEYS),
        "healing_potion_item_key": HEALING_POTION_ITEM_KEY,
        "healing_potion_economy": dict(CHAPTER_ONE_HEALING_POTION_ECONOMY),
        "healing_potion_surcharge_ids": [row["id"] for row in CHAPTER_ONE_HEALING_POTION_SURCHARGE_CATALOG],
        "moral_wounded_bandit_seen": MORAL_WOUNDED_BANDIT_SEEN_FLAG,
        "moral_wounded_bandit_prefix_flags": sorted(MORAL_WOUNDED_BANDIT_PREFIX_FLAGS),
        "moral_wounded_bandit_outcomes": sorted(MORAL_WOUNDED_BANDIT_OUTCOME_FLAGS),
        "moral_wounded_bandit_aftermath": sorted(MORAL_WOUNDED_BANDIT_AFTERMATH_FLAGS),
        "moral_wounded_bandit_all_flags": sorted(MORAL_WOUNDED_BANDIT_QUEST_FLAG_KEYS),
        "bandit_shrine_evidence_flag": BANDIT_SHRINE_EVIDENCE_FLAG,
        "p0_class_power_action_keys": sorted(CHAPTER_ONE_P0_CLASS_POWER_ACTION_KEYS),
        "p0_spellcasting_classes": sorted(CHAPTER_ONE_P0_SPELLCASTING_CLASS_KEYS),
        "p0_full_caster_l1_slots": dict(CHAPTER_ONE_P0_FULL_CASTER_L1_SLOTS),
        "p0_extension_map_entity_ids": sorted(CHAPTER_ONE_P0_EXTENSION_MAP_ENTITY_IDS),
        "p0_mvp_class_entity_ids": sorted(CHAPTER_ONE_P0_MVP_CLASS_ENTITY_IDS),
        "p1_spine_monsters": sorted(CHAPTER_ONE_P1_SPINE_MONSTER_KEYS),
        "p1_modeled_spells": sorted(CHAPTER_ONE_P1_MODELED_SPELL_KEYS),
        "p1_extension_map_entity_ids": sorted(CHAPTER_ONE_P1_EXTENSION_MAP_ENTITY_IDS),
        "p1_class_feature_entity_ids": sorted(CHAPTER_ONE_P1_CLASS_FEATURE_ENTITY_IDS),
        "p2_scene_modeled_spells": sorted(CHAPTER_ONE_P2_SCENE_MODELED_SPELL_KEYS),
        "player_facing_modeled_spells": sorted(CHAPTER_ONE_PLAYER_FACING_MODELED_SPELL_KEYS),
        "mvp_race_keys": sorted(CHAPTER_ONE_MVP_RACE_KEYS),
        "srd_item4_closure_entity_ids": sorted(CHAPTER_ONE_SRD_ITEM4_CLOSURE_ENTITY_IDS),
        "srd_item4_closure_ready": chapter_one_srd_item4_closure_ready(),
        "srd_tranche_layers_ready": chapter_one_srd_tranche_layers_ready(),
        "srd_scoped_closure_ready": chapter_one_srd_scoped_closure_ready(),
    }