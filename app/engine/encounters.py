"""Encounter catalog and difficulty scaling.

The engine owns every number here. Difficulty is applied by mutating a template's
stats, never by asking the model, so the same seed and difficulty always produce
the same fight.

Damage is kept as structured parts (`damage_dice`, `damage_bonus`) and only
rendered into the legacy "1d6+2" string for `MonsterState`, which keeps stored
`character.combatant` payloads backward compatible.
"""
import re
from dataclasses import dataclass, replace

from .srd_chapter_one_facts import (
    BANDIT_CAPTAIN_FULL_TEMPLATE_KEY,
    BANDIT_CAPTAIN_UNDERLEVEL_TEMPLATE_KEY,
    BANDIT_SHRINE_EVIDENCE_FLAG,
    CHAPTER_ONE_BANDIT_CAMP_LOCATION,
    FLAG_BANDIT_SOCIAL_CHALLENGE_DONE,
    FLAG_BANDIT_STEALTH_CHALLENGE_DONE,
    FLAG_VAULT_UNLOCKED,
    chapter_one_hooks_artifact,
)

_CHAPTER_ONE_P0_BANDIT_MONSTERS = frozenset(chapter_one_hooks_artifact()["p0_bandit_monsters"])
CHAPTER_ONE_P0_BANDIT_MONSTER_KEYS = _CHAPTER_ONE_P0_BANDIT_MONSTERS
CHAPTER_ONE_BANDIT_MONSTER_KEYS = _CHAPTER_ONE_P0_BANDIT_MONSTERS
BANDIT_CAPTAIN_TEMPLATE_KEYS = frozenset(k for k in _CHAPTER_ONE_P0_BANDIT_MONSTERS if k != "bandit")
CHAPTER_ONE_BANDIT_CAPTAIN_MONSTER_KEYS = BANDIT_CAPTAIN_TEMPLATE_KEYS
from .locations import LOCATIONS
from .models import DIFFICULTIES, CharacterState, MonsterState


@dataclass(frozen=True)
class MonsterTemplate:
    key: str
    name: str
    tier: int
    hp: int
    armor_class: int
    attack_bonus: int
    damage_dice: str
    damage_bonus: int
    reward_xp: int
    # Applied only by apply_damage_type_modifiers. Empty means that trait is not modeled.
    damage_vulnerabilities: tuple[str, ...] = ()
    damage_resistances: tuple[str, ...] = ()
    damage_immunities: tuple[str, ...] = ()


@dataclass(frozen=True)
class DifficultyProfile:
    """Multipliers and flat adjustments applied to a monster template."""

    key: str
    label: str
    hp_multiplier: float
    armor_class_delta: int
    attack_delta: int
    damage_delta: int
    xp_multiplier: float


DIFFICULTY_PROFILES = {
    # Gentler than 5e baseline: enemies hit less often for less damage.
    "easy": DifficultyProfile("easy", "Easy", 0.75, -1, -2, -2, 1.0),
    "normal": DifficultyProfile("normal", "Normal", 1.0, 0, 0, 0, 1.0),
    # Deadlier: tougher hide, better attack, heavier hits, and more XP to match.
    "hard": DifficultyProfile("hard", "Hard", 1.35, 2, 2, 2, 1.35),
}

MONSTERS = {
    # SRD 5.1 Goblin: AC 15 (leather + shield), HP 7, scimitar +4 (1d6+2). XP matches CR 1/4.
    "goblin": MonsterTemplate("goblin", "Goblin scout", 1, 7, 15, 4, "1d6", 2, 50),
    "kobold": MonsterTemplate("kobold", "Kobold skirmisher", 1, 5, 12, 3, "1d4", 1, 35),
    "wolf": MonsterTemplate("wolf", "Starving wolf", 1, 11, 13, 4, "1d6", 2, 60),
    "skeleton": MonsterTemplate("skeleton", "Rattling skeleton", 1, 13, 13, 4, "1d6", 2, 50),
    # SRD 5.1 Bandit: AC 12, HP 11, scimitar +3 (1d6+1). Light crossbow is the ranged profile.
    "bandit": MonsterTemplate("bandit", "Road bandit", 2, 11, 12, 3, "1d6", 1, 70),
    "hobgoblin": MonsterTemplate("hobgoblin", "Hobgoblin soldier", 2, 11, 18, 3, "1d8", 1, 85),
    "ghoul": MonsterTemplate("ghoul", "Cellar ghoul", 2, 22, 12, 4, "1d8", 2, 110),
    "orc": MonsterTemplate("orc", "Orc marauder", 2, 15, 13, 5, "1d12", 3, 100),
    "bandit_captain": MonsterTemplate(
        "bandit_captain", "Bandit captain", 3, 28, 15, 5, "1d8", 3, 150,
    ),
    # Under the tier-3 gate: weaker captain for voluntary early steel OR spent soft paths.
    # Tuned so a level-one party can win with healing (~75% across classes in Monte Carlo),
    # while the full captain remains the L3+ threat.
    "bandit_captain_alerted": MonsterTemplate(
        "bandit_captain_alerted", "Alerted bandit captain", 1, 14, 12, 2, "1d6", 0, 80,
    ),
    "ogre": MonsterTemplate("ogre", "Cellar ogre", 3, 44, 11, 6, "2d8", 4, 200),
    "bell_warden": MonsterTemplate(
        "bell_warden", "Bell Warden", 3, 38, 15, 6, "1d10", 4, 180,
    ),
    # Nové typy — Phase 1
    # Giant Spider: pomalý ale jedovatý, pavučinová past
    "giant_spider": MonsterTemplate("giant_spider", "Giant spider", 2, 16, 14, 4, "1d6", 2, 100),
    # SRD 5.1 Shadow: AC 12, HP 16, Strength Drain +4 to hit, 2d6+2 necrotic, plus 1d4 Strength.
    "shadow": MonsterTemplate(
        "shadow", "Shadow", 2, 16, 12, 4, "2d6", 2, 110,
        damage_vulnerabilities=("radiant",),
    ),
    # Cultist: fanatický, přivolává posilu
    "cultist": MonsterTemplate("cultist", "Fanatical cultist", 2, 9, 12, 4, "1d6", 1, 80),
    # Animated Armor: velmi vysoké AC, ale pomalý
    "animated_armor": MonsterTemplate("animated_armor", "Animated armor", 3, 33, 18, 4, "1d6", 2, 160),
    # Dire Wolf: rychlý, pack animal — silnější než obyčejný vlk
    "dire_wolf": MonsterTemplate("dire_wolf", "Dire wolf", 2, 22, 14, 5, "1d8", 2, 120),
}

DEX_SAVE_MODIFIERS = {
    "goblin": 2,
    "kobold": 2,
    "wolf": 2,
    "skeleton": 2,
    "bandit": 1,
    "hobgoblin": 1,
    "ghoul": 2,
    "orc": 1,
    "bandit_captain": 2,
    "bandit_captain_alerted": 2,
    "ogre": -1,
    "bell_warden": 0,
    "giant_spider": 2,
    "shadow": 2,
    "cultist": 1,
    "animated_armor": -2,
    "dire_wolf": 2,
}

WIS_SAVE_MODIFIERS = {
    "wolf": 1,
    "kobold": -1,
    "cultist": 2,
    "goblin": -1,
}

# SRD traits that MonsterTemplate / EnemySaveAbility cannot store.
SRD_UNMAPPED_MONSTER_TRAITS: dict[str, tuple[str, ...]] = {
    "goblin": ("Nimble Escape: Disengage or Hide as a bonus action",),
    "bandit": (
        "Challenge XP is 25 in the SRD; this chapter awards 70",
    ),
    "bandit_captain": (
        "SRD captain is 65 HP with three attacks and Parry; this chapter uses a reduced captain",
    ),
    "shadow": (
        "Strength Drain death at 0 does not spawn a new shadow (no hour clock or second creature)",
        "the attack deals necrotic damage; the engine does not track damage type on monster swings",
        "nonmagical weapon resistances, damage immunities, and condition immunities are not applied",
        "Amorphous, Shadow Stealth, Sunlight Weakness",
        "Challenge XP is 100 in the SRD; this chapter awards 110",
    ),
    "bell_warden": ("No SRD stat block — chapter boss, not a mapped creature",),
}

# The default fight when a player attacks without naming a target.
DEFAULT_MONSTER = "goblin"


def parse_damage(damage: str) -> tuple[str, int]:
    """Split a legacy "1d6+2" damage string into (dice, bonus)."""
    dice, separator, bonus = damage.partition("+")
    return dice, int(bonus) if separator and bonus else 0


def format_damage(dice: str, bonus: int) -> str:
    return f"{dice}+{bonus}" if bonus else dice


def tier_allowed_for_level(template: MonsterTemplate, level: int) -> bool:
    """Gate encounter pool picks by character level (tier 1 at L1+, tier 2 at L2+, etc.)."""
    if template.tier <= 1:
        return level >= 1
    if template.tier == 2:
        return level >= 2
    if template.tier == 3:
        return level >= 3
    return level >= 4


def minimum_level_for_tier(tier: int) -> int:
    if tier <= 1:
        return 1
    if tier == 2:
        return 2
    if tier == 3:
        return 3
    return 4


def bandit_camp_captain_fight_allowed(character: CharacterState) -> bool:
    """At Bandit Camp without ledger evidence, fighting the captain is a legal ledger path."""
    if character.location != CHAPTER_ONE_BANDIT_CAMP_LOCATION:
        return False
    return not bool(character.quest_flags.get(BANDIT_SHRINE_EVIDENCE_FLAG))


def bandit_camp_captain_fail_forward(character: CharacterState) -> bool:
    """Both soft approaches spent — combat leads the chip row and fail-forward copy."""
    if not bandit_camp_captain_fight_allowed(character):
        return False
    flags = character.quest_flags
    return bool(
        flags.get(FLAG_BANDIT_STEALTH_CHALLENGE_DONE)
        and flags.get(FLAG_BANDIT_SOCIAL_CHALLENGE_DONE)
    )


BANDIT_CAPTAIN_TEMPLATE_KEYS = CHAPTER_ONE_BANDIT_CAPTAIN_MONSTER_KEYS
CHAPTER_ONE_P0_BANDIT_MONSTER_KEYS = CHAPTER_ONE_BANDIT_MONSTER_KEYS


def resolve_bandit_captain_encounter_key(character: CharacterState) -> str:
    """Pick full vs alerted captain. Underleveled camp fights use the weaker alerted fight."""
    full = MONSTERS[BANDIT_CAPTAIN_FULL_TEMPLATE_KEY]
    if bandit_camp_captain_fight_allowed(character) and not tier_allowed_for_level(
        full, character.level
    ):
        return BANDIT_CAPTAIN_UNDERLEVEL_TEMPLATE_KEY
    return BANDIT_CAPTAIN_FULL_TEMPLATE_KEY


def attack_block_message(character: CharacterState, key: str) -> str:
    """Why a named attack cannot start — must agree with monster_allowed_for_character()."""
    if key not in MONSTERS:
        return "No enemy is in front of you. Explore the area or wait for a threat to appear."
    template = MONSTERS[key]
    min_level = minimum_level_for_tier(template.tier)

    if key == "bell_warden":
        if character.location != "The Bell Warden's Pit":
            return (
                "The Bell Warden waits in the Bell Warden's Pit. "
                "Travel to the pit before you challenge it."
            )
        if not character.quest_flags.get("vault_unlocked"):
            return (
                "The Bell Warden's Pit is sealed until you unlock the Vault route with Caldus."
            )

    location = LOCATIONS.get(character.location)
    pool = location.encounter_pool if location else ()
    if key not in pool:
        if key == "bell_warden":
            return (
                "The Bell Warden waits in the Bell Warden's Pit. "
                "Travel to the pit before you challenge it."
            )
        return f"No {template.name.lower()} is here for you to fight."

    # Universal tier gate. Camp captain fights are allowed by monster_allowed_for_character
    # and remapped to bandit_captain_alerted at encounter build — this branch is denial-only.
    if not tier_allowed_for_level(template, character.level):
        return (
            f"{template.name} is beyond your current experience (you are level {character.level}; "
            f"reach at least level {min_level} by winning fights and exploring before you attack)."
        )

    return f"No {template.name.lower()} is here for you to fight."


def filter_encounter_pool(pool: tuple[str, ...] | list[str], level: int) -> list[str]:
    keys = [key for key in pool if key in MONSTERS and tier_allowed_for_level(MONSTERS[key], level)]
    if keys:
        return keys
    in_pool = [key for key in pool if key in MONSTERS]
    if not in_pool:
        return [DEFAULT_MONSTER]
    for key in sorted(in_pool, key=lambda item: (MONSTERS[item].tier, item)):
        if tier_allowed_for_level(MONSTERS[key], level):
            return [key]
    safe = sorted(
        (monster_key for monster_key in MONSTERS if tier_allowed_for_level(MONSTERS[monster_key], level)),
        key=lambda item: (MONSTERS[item].tier, item),
    )
    return [safe[0]] if safe else [DEFAULT_MONSTER]


def monster_key_from_phrase(phrase: str) -> str | None:
    """Resolve a player phrase to a monster catalog key, or None if nothing matches."""
    text = re.sub(r"\s+", " ", phrase.strip()).casefold()
    if not text:
        return None
    # Longest key/name first so "bandit captain" does not collapse to "bandit".
    by_specificity = sorted(
        MONSTERS.items(),
        key=lambda item: max(len(item[0]), len(item[1].name)),
        reverse=True,
    )
    for key, template in by_specificity:
        if key == text or template.name.casefold() == text:
            return key
    for key, template in by_specificity:
        name = template.name.casefold()
        if key in text or name in text:
            return key
    for key, template in by_specificity:
        first = template.name.casefold().split(" ", 1)[0]
        if len(first) >= 4 and first in text:
            return key
    return None


def _template_damage_traits(key: str, template: MonsterTemplate) -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]:
    """Pin supplies resist/vuln/immune when the engine template omits them."""
    if template.damage_vulnerabilities or template.damage_resistances or template.damage_immunities:
        return (
            template.damage_vulnerabilities,
            template.damage_resistances,
            template.damage_immunities,
        )
    from .srd_monster_traits import resolve_monster_combat_facts_from_pin

    facts = resolve_monster_combat_facts_from_pin(key)
    if facts is None:
        return (), (), ()
    return facts.damage_vulnerabilities, facts.damage_resistances, facts.damage_immunities


def monster_template_key(monster: MonsterState) -> str:
    stored = (monster.template_key or "").strip()
    if stored in MONSTERS:
        return stored
    for key, template in MONSTERS.items():
        if template.name == monster.name:
            return key
    matched = monster_key_from_phrase(monster.name)
    return matched if matched else DEFAULT_MONSTER


def apply_damage_type_modifiers(
    monster: MonsterState,
    damage: int,
    damage_type: str,
) -> tuple[int, list[str], dict]:
    """Apply one catalog vulnerability, resistance, or immunity.

    Only tuples stored on the monster template are applied. Weapon swings do
    not call this — monster attack damage types are not tracked. Immunity wins.
    Resistance and vulnerability on the same type cancel to normal damage.
    """
    if damage <= 0 or not (damage_type or "").strip():
        return damage, [], {}
    from .srd_damage_facts import require_damage_type_id

    require_damage_type_id(damage_type)
    key = monster_template_key(monster)
    template = MONSTERS.get(key)
    if template is None:
        return damage, [], {}
    vulnerabilities, resistances, immunities = _template_damage_traits(key, template)
    dtype = damage_type.casefold()
    extras: dict = {"damage_type": dtype, "damage_before_traits": damage}
    if dtype in immunities:
        extras["immunity"] = dtype
        return 0, [f"{monster.name} is immune to {dtype} damage."], extras
    vulnerable = dtype in vulnerabilities
    resistant = dtype in resistances
    if vulnerable and resistant:
        return damage, [], extras
    if resistant:
        reduced = damage // 2
        extras["resistance"] = dtype
        return (
            reduced,
            [f"{monster.name} resists {dtype} damage ({damage} → {reduced})."],
            extras,
        )
    if vulnerable:
        doubled = damage * 2
        extras["vulnerability"] = dtype
        return (
            doubled,
            [f"{monster.name} is vulnerable to {dtype} damage ({damage} → {doubled})."],
            extras,
        )
    return damage, [], {}


# MVP catalog attacks are melee weapon swings unless listed here (future ranged foes).
RANGED_ATTACK_MONSTERS: frozenset[str] = frozenset({"kobold"})


def enemy_attack_is_melee(template_key: str) -> bool:
    return template_key not in RANGED_ATTACK_MONSTERS


def monster_allowed_for_character(character: CharacterState, key: str) -> bool:
    """Whether this monster may appear in combat for the hero's current chapter state.

    Order is intentional and audit-friendly:
    1) catalog + location pool
    2) encounter-specific prerequisites (Bell Warden pit + vault)
    3) universal tier/level gate
    4) single camp waiver: Bandit Camp captain while ledger evidence is still open
       (creation remaps underleveled fights to bandit_captain_alerted)
    """
    if key not in MONSTERS:
        return False
    location = LOCATIONS.get(character.location)
    pool = location.encounter_pool if location else ()
    if key not in pool:
        return False

    if key == "bell_warden":
        if character.location != "The Bell Warden's Pit":
            return False
        if not character.quest_flags.get(FLAG_VAULT_UNLOCKED):
            return False

    if tier_allowed_for_level(MONSTERS[key], character.level):
        return True

    # Only the Bandit Camp captain may waive the tier gate (voluntary steel or fail-forward).
    return key == BANDIT_CAPTAIN_FULL_TEMPLATE_KEY and bandit_camp_captain_fight_allowed(character)


def resolve_template(target: str | None) -> MonsterTemplate:
    """Find a monster template by key or by a word in its name."""
    if not target:
        return MONSTERS[DEFAULT_MONSTER]
    text = target.lower()
    for template in MONSTERS.values():
        if template.key == text:
            return template
    for template in MONSTERS.values():
        if template.key in text or template.name.split()[0].lower() in text:
            return template
    return MONSTERS[DEFAULT_MONSTER]


def build_monster(difficulty: str = "normal", target: str | None = None) -> MonsterState:
    """Build a scaled monster for the given difficulty and named target."""
    profile = DIFFICULTY_PROFILES.get(difficulty, DIFFICULTY_PROFILES["normal"])
    template = resolve_template(target)
    scaled = scale_template(template, profile)
    from .srd_monster_traits import monster_ability_modifiers_from_pin

    pin_mods = monster_ability_modifiers_from_pin(scaled.key)
    if pin_mods is not None:
        saving_throws = {
            "dexterity": pin_mods.get("dexterity", 0),
            "wisdom": pin_mods.get("wisdom", 0),
        }
    else:
        saving_throws = {
            "dexterity": DEX_SAVE_MODIFIERS.get(scaled.key, 0),
            "wisdom": WIS_SAVE_MODIFIERS.get(scaled.key, 0),
        }
    return MonsterState(
        name=scaled.name,
        hp=scaled.hp,
        max_hp=scaled.hp,
        armor_class=scaled.armor_class,
        attack_bonus=scaled.attack_bonus,
        damage=format_damage(scaled.damage_dice, scaled.damage_bonus),
        reward_xp=scaled.reward_xp,
        template_key=scaled.key,
        saving_throws=saving_throws,
    )


def scale_template(template: MonsterTemplate, profile: DifficultyProfile) -> MonsterTemplate:
    """Apply a difficulty profile, keeping every stat inside sane bounds."""
    return replace(
        template,
        hp=max(1, round(template.hp * profile.hp_multiplier)),
        armor_class=max(5, template.armor_class + profile.armor_class_delta),
        attack_bonus=template.attack_bonus + profile.attack_delta,
        damage_bonus=max(0, template.damage_bonus + profile.damage_delta),
        reward_xp=max(1, round(template.reward_xp * profile.xp_multiplier)),
    )