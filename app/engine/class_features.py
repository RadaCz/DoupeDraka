"""SRD 5.1 level-1 class identity — engine-authoritative (Sprint 21)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .chapter_one_srd_data import (
    CHAPTER_ONE_P0_CLASS_POWER_ACTION_KEYS,
    SECOND_WIND_FEATURE_RESOURCE_ID,
    USE_SECOND_WIND_ACTION_KEY,
)
from .equipment import (
    WEAPONS,
    armor_for_label,
    equipped_armor_instance,
    equipped_shield_instance,
    equipped_weapon,
    proficiency_bonus,
)
from .spells import spell_level

if TYPE_CHECKING:
    from .models import CharacterState
    from .service import GameEngine

FIGHTING_STYLES = frozenset({"defense", "dueling"})
ROGUE_EXPERTISE_PICKS = 2
MVP_CLERIC_DOMAINS = frozenset({"life"})
LIFE_DOMAIN_SPELLS = ("Bless", "Cure Wounds")
DOMAIN_LABEL = "life"

SECOND_WIND_DICE = "1d10"
# Read-only catalog mirrors (authority: chapter_one_srd_data).
CLASS_POWER_ACTION_SECOND_WIND = USE_SECOND_WIND_ACTION_KEY
P0_CLASS_POWER_ACTION_KEYS = CHAPTER_ONE_P0_CLASS_POWER_ACTION_KEYS
SECOND_WIND_RESOURCE_ID = SECOND_WIND_FEATURE_RESOURCE_ID
SNEAK_ATTACK_BASE_DICE = "1d6"
# Crypt echo Shadow is the Chapter One undead proof beat (with skeleton/ghoul/zombie).
UNDEAD_MONSTER_KEYS = frozenset({"skeleton", "ghoul", "zombie", "shadow"})
# MVP tier-1 undead templates approximate SRD CR 1/2 or lower for Destroy Undead (L5+).
UNDEAD_DESTROYABLE_TEMPLATE_KEYS = frozenset({"skeleton", "zombie", "shadow"})

ASI_BOOST = 2
ABILITY_CAP = 20


def ensure_class_identity_defaults(character: CharacterState) -> None:
    """Hydrate missing Sprint 21 fields on legacy saves."""
    if character.character_class == "fighter" and not character.fighting_style:
        character.fighting_style = "defense"
    if character.character_class == "cleric" and not character.divine_domain:
        character.divine_domain = DOMAIN_LABEL
    if character.character_class == "cleric":
        apply_life_domain_prepared_spells(character)
    if character.character_class == "rogue" and not character.expertise_skills:
        character.expertise_skills = default_rogue_expertise_skills(character.skill_proficiencies)
    if not character.quest_flags.get("s21_class_identity_v1"):
        if character.character_class == "fighter":
            character.fighting_style = character.fighting_style or "defense"
            character.second_wind_available = True
        if character.character_class == "wizard":
            character.arcane_recovery_available = True
        if character.character_class == "cleric":
            character.divine_domain = character.divine_domain or DOMAIN_LABEL
        character.quest_flags["s21_class_identity_v1"] = True
    reconcile_level_gated_features(character)


def validate_fighting_style(style: str) -> str:
    key = (style or "defense").casefold().strip()
    if key not in FIGHTING_STYLES:
        raise ValueError(f"Fighting style must be one of: {', '.join(sorted(FIGHTING_STYLES))}")
    return key


def validate_divine_domain(domain: str) -> str:
    key = (domain or DOMAIN_LABEL).casefold().strip()
    if key not in MVP_CLERIC_DOMAINS:
        raise ValueError(f"MVP supports only Life domain ({', '.join(sorted(MVP_CLERIC_DOMAINS))})")
    return key


def default_rogue_expertise_skills(proficiencies: list[str]) -> list[str]:
    """Prefer Stealth (Hide) + Sleight of Hand (tools/vault) for Ch1 class identity."""
    ordered: list[str] = []
    preferred = ("Stealth", "Sleight of Hand", "Acrobatics", "Perception", "Investigation", "Athletics")
    pool = [skill for skill in proficiencies if skill]
    for skill in preferred:
        if skill in pool and skill not in ordered:
            ordered.append(skill)
        if len(ordered) >= ROGUE_EXPERTISE_PICKS:
            return ordered[:ROGUE_EXPERTISE_PICKS]
    for skill in pool:
        if skill not in ordered:
            ordered.append(skill)
        if len(ordered) >= ROGUE_EXPERTISE_PICKS:
            break
    return ordered[:ROGUE_EXPERTISE_PICKS]


def validate_expertise_skills(
    character_class: str,
    proficiencies: list[str],
    picks: list[str],
) -> list[str]:
    if character_class != "rogue":
        if picks:
            raise ValueError("Only rogues choose Expertise at level 1")
        return []
    if len(picks) != ROGUE_EXPERTISE_PICKS:
        raise ValueError(f"Rogue must choose exactly {ROGUE_EXPERTISE_PICKS} skills for Expertise")
    proficiencies_set = set(proficiencies)
    invalid = [skill for skill in picks if skill not in proficiencies_set]
    if invalid:
        raise ValueError("Expertise skills must be among your skill proficiencies: " + ", ".join(invalid))
    if len(set(picks)) != len(picks):
        raise ValueError("Expertise skills must be distinct")
    return list(picks)


def skill_proficiency_multiplier(character: CharacterState, skill: str) -> int:
    if skill not in character.skill_proficiencies:
        return 0
    base = proficiency_bonus(character.level)
    if skill in character.expertise_skills:
        return base * 2
    return base


def defense_style_ac_bonus(character: CharacterState) -> int:
    if character.character_class != "fighter" or character.fighting_style != "defense":
        return 0
    entry = equipped_armor_instance(character)
    if not entry:
        return 0
    armor = armor_for_label(entry.get("name", ""))
    if armor and armor.category in {"light", "medium", "heavy"}:
        return 1
    return 0


def _wielding_second_weapon(character: CharacterState) -> bool:
    """SRD Dueling requires no other weapons; a shield in the off-hand is fine.

    The equipment model only exposes one `weapon` slot, so normal equip cannot
    dual-wield. Count legacy/manual doubles where more than one weapon entry is
    marked as the equipped weapon.
    """
    from .equipment import WEAPONS, _equipped_slot, gear_definition_key

    weapon_slots = 0
    for entry in character.item_instances:
        slot = _equipped_slot(entry)
        if slot == "weapon":
            weapon_slots += 1
            continue
        if slot == "shield":
            continue
        if entry.get("equipped"):
            key = entry.get("definition_id") or gear_definition_key(str(entry.get("name") or ""))
            if key in WEAPONS and key != "unarmed":
                weapon_slots += 1
    return weapon_slots > 1


def dueling_style_damage_bonus(
    character: CharacterState,
    weapon,
    *,
    thrown: bool = False,
) -> int:
    """SRD Fighting Style: Dueling — +2 damage with a one-handed melee weapon.

    Shield is allowed. A second weapon is not. Thrown attacks and two-handed /
    ranged weapons do not qualify. Bonus is exactly +2 and applied once by the
    caller (never stacked inside this helper).
    """
    if character.character_class != "fighter" or character.fighting_style != "dueling":
        return 0
    if thrown:
        return 0
    if weapon.key == "unarmed":
        return 0
    if getattr(weapon, "weapon_type", "melee") != "melee":
        return 0
    props = set(getattr(weapon, "properties", ()) or ())
    if "two-handed" in props:
        return 0
    if _wielding_second_weapon(character):
        return 0
    return 2


def _combat_flag(character: CharacterState, key: str, default: bool = False) -> bool:
    return bool(character.combat_flags.get(key, default))


def _set_combat_flag(character: CharacterState, key: str, value: bool) -> None:
    character.combat_flags[key] = value


def reset_player_combat_class_flags(character: CharacterState) -> None:
    from .combat_action_economy import reset_player_turn_economy

    reset_player_turn_economy(character)


def mark_player_turn_start(character: CharacterState) -> None:
    from .combat_action_economy import reset_player_turn_economy
    from .combat_positioning import reset_movement_on_player_turn

    reset_player_turn_economy(character)
    reset_movement_on_player_turn(character)


def sneak_attack_dice(level: int) -> str:
    count = 1 + max(0, (level - 1) // 2)
    return f"{count}d6"


def sneak_attack_eligible(character: CharacterState, weapon, *, hit: bool) -> tuple[bool, str]:
    if not hit or character.character_class != "rogue":
        return False, ""
    if _combat_flag(character, "sneak_attack_used"):
        return False, "already_used"
    if not weapon.finesse and weapon.ability != "dexterity":
        return False, "weapon"
    if _combat_flag(character, "attack_disadvantage"):
        return False, "disadvantage"
    if (
        _combat_flag(character, "attack_advantage")
        or _combat_flag(character, "hidden")
        or _combat_flag(character, "bell_warden_weakness_advantage")
    ):
        return True, "advantage"
    return False, "no_advantage"


def apply_sneak_attack(
    engine: GameEngine,
    character: CharacterState,
    weapon,
    *,
    critical: bool,
) -> tuple[int, dict]:
    dice = sneak_attack_dice(character.level)
    extra = engine.roll(dice, 0, critical)
    _set_combat_flag(character, "sneak_attack_used", True)
    return extra.total, {
        "kind": "sneak_attack",
        "dice": dice,
        "damage": extra.total,
        "critical": critical,
        "roll": engine._roll_facts(extra),
    }


def use_second_wind(engine: GameEngine, character: CharacterState) -> tuple[bool, list[str], dict]:
    from .combat_action_economy import spend_bonus_action

    if character.character_class != "fighter":
        return False, ["Only a fighter can use Second Wind."], {}
    if not character.second_wind_available:
        return False, ["Second Wind is spent until you finish a short or long rest."], {}
    ok, reason = spend_bonus_action(character)
    if not ok:
        return False, [reason], {}
    healing = engine.roll(SECOND_WIND_DICE, character.level)
    before = character.hp
    character.hp = min(character.max_hp, character.hp + max(0, healing.total))
    gained = character.hp - before
    character.second_wind_available = False
    from .turn_resolution import beat_healing

    engine._record_resolution_beat(
        beat_healing(
            actor="hero",
            amount=gained,
            character=character,
            source="second_wind",
            roll=healing,
            resource_id="second_wind",
            resource_available_after=character.second_wind_available,
        )
    )
    facts = {
        "kind": "second_wind",
        "healing": gained,
        "dice_roll": engine._roll_facts(healing),
        "hp_after": character.hp,
    }
    return True, [
        f"Second Wind restores {gained} HP (1d10+{character.level}). "
        f"Your HP: {character.hp}/{character.max_hp}."
    ], facts


def apply_level_up_class_features(character: CharacterState) -> tuple[list[str], list[str]]:
    """Grant level-gated MVP class features exactly once per level increase."""
    mechanical: list[str] = []
    deferred: list[str] = []
    level = character.level
    klass = character.character_class
    if level == 2:
        if klass == "fighter":
            character.action_surge_available = True
            mechanical.append("Action Surge")
        elif klass == "rogue":
            mechanical.append("Cunning Action")
        elif klass == "cleric":
            mechanical.append("Channel Divinity")
            character.channel_divinity_available = True
        elif klass == "wizard":
            deferred.append("Arcane Tradition")
    elif level == 4:
        from .catalog import CLASSES

        primary = CLASSES[klass].primary if klass in CLASSES else "strength"
        old = character.abilities.get(primary, 10)
        new = min(ABILITY_CAP, old + ASI_BOOST)
        gained = new - old
        if gained > 0:
            character.abilities[primary] = new
            mechanical.append(f"Ability Score Improvement (+{gained} {primary.capitalize()})")
        else:
            deferred.append("Ability Score Improvement (primary stat already at cap)")
    elif level == 5:
        if klass == "fighter":
            character.extra_attack_available = True
            mechanical.append("Extra Attack")
        elif klass == "rogue":
            character.uncanny_dodge_available = True
            mechanical.append("Uncanny Dodge")
        elif klass == "cleric":
            character.destroy_undead_available = True
            mechanical.append("Destroy Undead (CR 1/2)")
        elif klass == "wizard":
            mechanical.append("3rd-level Spell Slots")
        elif klass in {"bard", "sorcerer", "druid"}:
            mechanical.append("3rd-level Spell Slots")
        elif klass in {"warlock"}:
            mechanical.append("2nd-level Pact Slots (upgraded)")
    return mechanical, deferred


def reconcile_level_gated_features(character: CharacterState) -> None:
    """Backfill Sprint 35 fields on legacy saves without duplicating level-up grants."""
    if character.character_class == "fighter" and character.level >= 2:
        if not character.quest_flags.get("s35_action_surge_sync"):
            if not character.action_surge_available and not character.in_combat:
                character.action_surge_available = True
            character.quest_flags["s35_action_surge_sync"] = True
    if character.character_class == "cleric" and character.level >= 2:
        if not character.quest_flags.get("s36_channel_divinity_sync"):
            if not character.channel_divinity_available and not character.in_combat:
                character.channel_divinity_available = True
            character.quest_flags["s36_channel_divinity_sync"] = True
    if character.character_class == "fighter" and character.level >= 5:
        if not getattr(character, "extra_attack_available", False):
            character.extra_attack_available = True
    if character.character_class == "rogue" and character.level >= 5:
        if not getattr(character, "uncanny_dodge_available", False):
            character.uncanny_dodge_available = True
    if character.character_class == "cleric" and character.level >= 5:
        if not getattr(character, "destroy_undead_available", False):
            character.destroy_undead_available = True


def use_action_surge(character: CharacterState) -> tuple[bool, list[str], dict]:
    from .combat_action_economy import FLAG_ACTION_USED, _flag

    if character.character_class != "fighter" or character.level < 2:
        return False, ["Only a level 2+ fighter can use Action Surge."], {}
    if not character.in_combat:
        return False, ["Action Surge can only be used during combat."], {}
    if not character.action_surge_available:
        return False, ["Action Surge is spent until you finish a short rest."], {}
    if not _flag(character, FLAG_ACTION_USED):
        return False, ["Take an action first, then use Action Surge for another action this turn."], {}
    character.combat_flags[FLAG_ACTION_USED] = False
    character.action_surge_available = False
    facts = {"kind": "action_surge", "extra_action": True}
    return True, ["Action Surge! You can take another action this turn."], facts


def on_short_rest_class_features(character: CharacterState) -> list[str]:
    from .feature_resources import restore_short_rest_exhaustible_features

    notes = restore_short_rest_exhaustible_features(character)
    # Arcane Recovery: once per long rest; a short rest only arms it when still available.
    if (
        character.character_class == "wizard"
        and character.arcane_recovery_available
        and not character.arcane_recovery_ready
    ):
        character.arcane_recovery_ready = True
        notes.append("Arcane Recovery is ready.")
    return notes


def clear_aid_hp_bonus(character: CharacterState) -> list[str]:
    bonus = int(character.quest_flags.pop("aid_hp_bonus", 0) or 0)
    if not bonus:
        return []
    character.max_hp = max(1, character.max_hp - bonus)
    character.hp = min(character.hp, character.max_hp)
    return [f"Aid ends — your maximum HP returns to {character.max_hp}."]


def on_long_rest_class_features(character: CharacterState) -> list[str]:
    from .feature_resources import restore_short_rest_exhaustible_features

    # Fighter/Cleric short-rest resources return on a long rest too. Do not arm
    # wizard Arcane Recovery here — long rest resets the long-rest cycle instead.
    notes = restore_short_rest_exhaustible_features(character)
    notes.extend(clear_aid_hp_bonus(character))
    if character.character_class == "wizard":
        changed = (not character.arcane_recovery_available) or character.arcane_recovery_ready
        character.arcane_recovery_available = True
        character.arcane_recovery_ready = False
        if changed:
            notes.append("Arcane Recovery is available again after your next short rest.")
    return notes


def arcane_recovery_slot_levels(level: int) -> int:
    return max(1, (level + 1) // 2)


def use_arcane_recovery(character: CharacterState) -> tuple[bool, list[str], dict]:
    if character.in_combat:
        return False, ["Arcane Recovery cannot be used during combat."], {}
    if character.character_class != "wizard":
        return False, ["Only a wizard can use Arcane Recovery."], {}
    if not character.arcane_recovery_available:
        return False, ["Arcane Recovery is spent until you finish a long rest."], {}
    if not character.arcane_recovery_ready:
        return (
            False,
            ["Arcane Recovery can only be used after you finish a short rest (while on a long-rest cycle)."],
            {},
        )
    budget = arcane_recovery_slot_levels(character.level)
    restored: dict[int, int] = {}
    for raw_level in sorted(character.max_spell_slots, key=lambda k: int(k)):
        slot_level = int(raw_level)
        cap = int(character.max_spell_slots.get(raw_level, character.max_spell_slots.get(slot_level, 0)))
        current = int(character.spell_slots.get(raw_level, character.spell_slots.get(slot_level, 0)))
        while current < cap and budget >= slot_level:
            current += 1
            budget -= slot_level
            restored[slot_level] = restored.get(slot_level, 0) + 1
        character.spell_slots[slot_level] = current
        if raw_level != slot_level:
            character.spell_slots.pop(raw_level, None)
    if not restored:
        return False, ["You have no spell slots to recover."], {}
    character.arcane_recovery_available = False
    character.arcane_recovery_ready = False
    total = sum(restored.values())
    facts = {"kind": "arcane_recovery", "slots_restored": restored, "slot_levels_total": total}
    return (
        True,
        [f"Arcane Recovery restores {total} spell slot level(s): {restored}."],
        facts,
    )


def disciple_of_life_bonus(character: CharacterState, spell_name: str, slot_level: int) -> int:
    if character.character_class != "cleric" or character.divine_domain != DOMAIN_LABEL:
        return 0
    if spell_level(spell_name) != 1 or spell_name not in {"Cure Wounds", "Healing Word"}:
        return 0
    return 2 + max(1, slot_level)


def apply_life_domain_prepared_spells(character: CharacterState) -> None:
    if character.divine_domain != DOMAIN_LABEL:
        return
    prepared = list(character.prepared_spells)
    for spell in LIFE_DOMAIN_SPELLS:
        if spell not in prepared:
            prepared.insert(0, spell)
    character.prepared_spells = prepared


def wizard_spellbook_limit() -> int:
    return 6


def wizard_prepared_count(character: CharacterState) -> int:
    mod = (character.abilities.get("intelligence", 10) - 10) // 2
    return max(1, mod + character.level)


def cleric_prepared_count(character: CharacterState) -> int:
    mod = (character.abilities.get("wisdom", 10) - 10) // 2
    return max(1, mod + character.level)


def rebuild_wizard_spellbook(character: CharacterState, level_one_spells: list[str]) -> None:
    cantrips = [name for name in character.known_spells if (spell_level(name) or 0) == 0]
    if not cantrips and character.prepared_spells:
        cantrips = [name for name in character.prepared_spells if (spell_level(name) or 0) == 0]
    book = list(cantrips)
    for spell in level_one_spells:
        if spell not in book:
            book.append(spell)
    character.known_spells = book
    limit = wizard_prepared_count(character)
    leveled = [s for s in book if (spell_level(s) or 0) > 0]
    character.prepared_spells = leveled[:limit]


def grant_dash_movement_ft(character: CharacterState) -> int:
    """Add movement equal to speed (feet). Caller must spend action/bonus first."""
    bonus_ft = max(0, int(character.speed or 30))
    character.combat_movement_remaining_ft = max(
        0, int(character.combat_movement_remaining_ft or 0)
    ) + bonus_ft
    return bonus_ft


def use_dash_action(character: CharacterState) -> tuple[bool, list[str], dict]:
    from .combat_action_economy import spend_action

    if not character.in_combat:
        return False, ["You can only Dash during combat."], {}
    ok, reason = spend_action(character)
    if not ok:
        return False, [reason], {}
    bonus_ft = grant_dash_movement_ft(character)
    facts = {"kind": "dash_action", "movement_granted_ft": bonus_ft}
    return (
        True,
        [
            f"Sprint grants {bonus_ft} ft of movement this turn "
            f"({character.combat_movement_remaining_ft} ft remaining)."
        ],
        facts,
    )


def use_cunning_dash(character: CharacterState) -> tuple[bool, list[str], dict]:
    from .combat_action_economy import spend_bonus_action

    if character.character_class != "rogue" or character.level < 2:
        return False, ["Cunning Action (Dash) requires rogue level 2."], {}
    if not character.in_combat:
        return False, ["You can only Dash during combat."], {}
    ok, reason = spend_bonus_action(character)
    if not ok:
        return False, [reason], {}
    bonus_ft = grant_dash_movement_ft(character)
    facts = {"kind": "cunning_dash", "movement_granted_ft": bonus_ft}
    return (
        True,
        [
            f"Cunning Action: Dash grants {bonus_ft} ft of movement this turn "
            f"({character.combat_movement_remaining_ft} ft remaining)."
        ],
        facts,
    )


def use_cunning_disengage(character: CharacterState) -> tuple[bool, list[str], dict]:
    from .combat_action_economy import spend_bonus_action
    from .combat_reactions import set_disengaged

    if character.character_class != "rogue" or character.level < 2:
        return False, ["Cunning Action (Disengage) requires rogue level 2."], {}
    if not character.in_combat:
        return False, ["You can only Disengage during combat."], {}
    ok, reason = spend_bonus_action(character)
    if not ok:
        return False, [reason], {}
    set_disengaged(character, True)
    facts = {"kind": "cunning_disengage", "disengaged": True}
    return (
        True,
        ["Cunning Action: Disengage — movement this turn will not provoke opportunity attacks."],
        facts,
    )


def _channel_divinity_dc(character: CharacterState) -> int:
    from .equipment import proficiency_bonus

    wis_mod = (character.abilities.get("wisdom", 10) - 10) // 2
    return 8 + proficiency_bonus(character.level) + wis_mod


def is_undead_template(template_key: str) -> bool:
    """True for MVP undead templates (Channel / Sacred Flame radiant signature)."""
    key = (template_key or "").strip().casefold()
    return key in UNDEAD_MONSTER_KEYS


def destroy_undead_applies(character: CharacterState, template_key: str) -> bool:
    """L5+ Destroy Undead: on failed Turn Undead save, eligible low-CR undead are destroyed."""
    if not getattr(character, "destroy_undead_available", False):
        return False
    if template_key in UNDEAD_DESTROYABLE_TEMPLATE_KEYS:
        return True
    from .encounters import MONSTERS

    template = MONSTERS.get(template_key)
    if template is None:
        return False
    return template.tier <= 1 and template_key in UNDEAD_MONSTER_KEYS


def use_preserve_life(engine: GameEngine, character: CharacterState) -> tuple[bool, list[str], dict]:
    if character.character_class != "cleric" or character.level < 2:
        return False, ["Preserve Life requires a level 2+ Life cleric with Channel Divinity."], {}
    if character.divine_domain != DOMAIN_LABEL:
        return False, ["Preserve Life is a Life Domain Channel Divinity option."], {}
    if not character.channel_divinity_available:
        return False, ["Channel Divinity is spent until you finish a short or long rest."], {}
    if character.hp >= character.max_hp:
        return False, ["You are already at full health — nothing to preserve."], {}
    pool = 5 * character.level
    half_cap = max(1, character.max_hp // 2)
    if character.hp >= half_cap:
        return (
            False,
            [
                "Preserve Life only restores HP up to half your maximum "
                f"({half_cap}/{character.max_hp})."
            ],
            {},
        )
    before = character.hp
    room = half_cap - character.hp
    heal = min(pool, room)
    character.hp = before + heal
    gained = character.hp - before
    character.channel_divinity_available = False
    facts = {
        "kind": "preserve_life",
        "healing": gained,
        "pool_hp": pool,
        "hp_after": character.hp,
    }
    return (
        True,
        [
            f"Channel Divinity: Preserve Life restores {gained} HP "
            f"({pool} HP pool at cleric level {character.level}). "
            f"Your HP: {character.hp}/{character.max_hp}."
        ],
        facts,
    )


def use_turn_undead(
    engine: GameEngine,
    character: CharacterState,
    monster,
) -> tuple[bool, list[str], dict]:
    from .encounters import monster_template_key

    if character.character_class != "cleric" or character.level < 2:
        return False, ["Turn Undead requires a level 2+ cleric with Channel Divinity."], {}
    if not character.in_combat or monster is None:
        return False, ["Turn Undead requires undead foes in combat."], {}
    if not character.channel_divinity_available:
        return False, ["Channel Divinity is spent until you finish a short or long rest."], {}
    key = monster_template_key(monster)
    if not is_undead_template(key):
        return False, [f"Turn Undead affects undead only — {monster.name} is unaffected."], {}
    dc = _channel_divinity_dc(character)
    wis_mod = int(monster.saving_throws.get("wisdom", 0))
    roll = engine.roll("1d20", wis_mod)
    save_succeeded = roll.total >= dc
    character.channel_divinity_available = False
    facts = {
        "kind": "turn_undead",
        "dc": dc,
        "roll_total": roll.total,
        "save_succeeded": save_succeeded,
        "target": monster.name,
    }
    if save_succeeded:
        lines = [
            f"Channel Divinity: Turn Undead — {monster.name} resists "
            f"Wisdom save ({roll.total} vs DC {dc}) and keeps fighting."
        ]
    elif destroy_undead_applies(character, key):
        monster.hp = 0
        facts["destroyed"] = True
        facts["destroy_undead"] = True
        lines = [
            f"Channel Divinity: Turn Undead — {monster.name} fails Wisdom save "
            f"({roll.total} vs DC {dc}) and crumbles (Destroy Undead, CR 1/2 or lower)."
        ]
    else:
        from .conditions import TURNED_ID, apply_monster_condition

        apply_monster_condition(
            monster,
            TURNED_ID,
            "turn_undead",
            applied_at_round=character.combat_round,
        )
        facts["turned"] = True
        lines = [
            f"Channel Divinity: Turn Undead — {monster.name} fails Wisdom save "
            f"({roll.total} vs DC {dc}) and is turned, unable to press the attack."
        ]
    return True, lines, facts


def try_hide_in_combat(engine: GameEngine, character: CharacterState) -> tuple[bool, list[str], dict]:
    """Hide in combat. Success grants advantage on the next attack.

    Intentional Chapter One deviation from SRD 5.1:
    - Level 1 rogues Hide as a bonus action. In the SRD, Hide is an action
      until Cunning Action at rogue level 2. The level-1 bonus action is a
      solo Sneak Attack setup; level 2+ spends the same bonus action and is
      labeled Cunning Action.
    - Success is a Stealth total of 12 or higher, not a contest against the
      foe's passive Perception.
    - Failure does not apply prone or frightened. It sets attack_disadvantage
      until the next turn economy reset (homebrew "exposed").
    """
    from .combat_action_economy import spend_bonus_action
    if character.character_class != "rogue":
        return False, ["Only a rogue can Hide as a bonus action in combat."], {}
    if not character.in_combat:
        return False, ["You can only Hide during combat."], {}
    ok, reason = spend_bonus_action(character)
    if not ok:
        return False, [reason], {}
    armor_entry = equipped_armor_instance(character)
    disadvantage = False
    if armor_entry:
        armor = armor_for_label(armor_entry.get("name", ""))
        if armor and armor.stealth_disadvantage:
            disadvantage = True
    mod = engine.skill_modifier(character, "Stealth")
    if disadvantage:
        roll_a, _ = engine._d20_check(character, mod)
        roll_b, note = engine._d20_check(character, mod)
        total = min(roll_a.total, roll_b.total)
        success = total >= 12
        note = f"{note} (disadvantage on Stealth)"
    else:
        roll, note = engine._d20_check(character, mod)
        total = roll.total
        success = total >= 12
    label = "Cunning Action: Hide" if character.level >= 2 else "Hide"
    facts = {
        "kind": "hide",
        "stealth_total": total,
        "success": success,
        "cunning_action": character.level >= 2,
    }
    if success:
        character.combat_flags["hidden"] = True
        character.combat_flags["attack_advantage"] = True
        return (
            True,
            [f"{label} — you melt into cover (Stealth {total}). Your next strike has advantage.{note}"],
            facts,
        )
    _set_combat_flag(character, "attack_disadvantage", True)
    return (
        True,
        [f"{label} — you fail to find cover (Stealth {total}). You are exposed.{note}"],
        facts,
    )


def attack_advantage_roll(
    engine: GameEngine,
    character: CharacterState,
    bonus: int,
    *,
    range_disadvantage: bool = False,
    target_advantage: bool = False,
    monster=None,
) -> tuple[object, int, str]:
    """Roll attack d20; use advantage when hidden."""
    advantage = (
        target_advantage
        or _combat_flag(character, "attack_advantage")
        or _combat_flag(character, "hidden")
        or _combat_flag(character, "bell_warden_weakness_advantage")
    )
    from .conditions import (
        has_condition,
        monster_has_condition,
        player_attacks_with_disadvantage_from_conditions,
        player_frightened_attack_disadvantage,
        prone_target_roll_flags,
    )

    from .waterway_arc import COMBAT_FLAG_STALKER_SPOOK_DISADV

    stalker_spook = _combat_flag(character, COMBAT_FLAG_STALKER_SPOOK_DISADV)
    disadvantage = (
        _combat_flag(character, "attack_disadvantage")
        or stalker_spook
        or range_disadvantage
        or player_attacks_with_disadvantage_from_conditions(character)
    )
    if has_condition(character, "prone"):
        disadvantage = True
    if monster is not None and monster_has_condition(monster, "prone"):
        distance = max(0, int(getattr(character, "combat_distance_ft", 0) or 0))
        prone_advantage, prone_disadvantage = prone_target_roll_flags(distance)
        advantage = advantage or prone_advantage
        disadvantage = disadvantage or prone_disadvantage
    if player_frightened_attack_disadvantage(character, monster):
        disadvantage = True
    if advantage and disadvantage:
        advantage = False
        disadvantage = False
        if stalker_spook:
            character.combat_flags[COMBAT_FLAG_STALKER_SPOOK_DISADV] = False
            stalker_spook = False
    from .models import RollResult

    if advantage:
        roll_a, _ = engine._d20_check(character, bonus)
        roll_b, note = engine._d20_check(character, bonus)
        if roll_b.total >= roll_a.total:
            combined = RollResult(
                "2d20",
                (roll_a.values[0], roll_b.values[0]),
                bonus,
                roll_b.total,
            )
            return combined, roll_b.values[0], note + " (advantage)"
        combined = RollResult(
            "2d20",
            (roll_a.values[0], roll_b.values[0]),
            bonus,
            roll_a.total,
        )
        return combined, roll_a.values[0], note + " (advantage)"
    if disadvantage:
        roll_a, _ = engine._d20_check(character, bonus)
        roll_b, note = engine._d20_check(character, bonus)
        chosen = roll_a if roll_a.total <= roll_b.total else roll_b
        combined = RollResult(
            "2d20",
            (roll_a.values[0], roll_b.values[0]),
            bonus,
            chosen.total,
        )
        if stalker_spook:
            character.combat_flags[COMBAT_FLAG_STALKER_SPOOK_DISADV] = False
            note = note + " (disadvantage — corridor stalker)"
        else:
            note = note + " (disadvantage)"
        return combined, chosen.values[0], note
    roll, note = engine._d20_check(character, bonus)
    return roll, roll.values[0], note


def public_class_feature_summary(character: CharacterState) -> dict:
    """API/sheet display hints — no mechanical secrets."""
    summary: dict = {
        "fighting_style": character.fighting_style or None,
        "expertise_skills": list(character.expertise_skills),
        "divine_domain": character.divine_domain or None,
        "second_wind_available": character.second_wind_available,
        "action_surge_available": character.action_surge_available,
        "channel_divinity_available": character.channel_divinity_available,
        "arcane_recovery_available": character.arcane_recovery_available,
        "arcane_recovery_ready": character.arcane_recovery_ready,
        "sneak_attack_dice": sneak_attack_dice(character.level) if character.character_class == "rogue" else None,
    }
    if character.character_class == "wizard":
        summary["spellbook_size"] = len([s for s in character.known_spells if (spell_level(s) or 0) > 0])
        summary["prepared_limit"] = wizard_prepared_count(character)
    if character.character_class == "cleric":
        summary["prepared_limit"] = cleric_prepared_count(character)
    return summary
