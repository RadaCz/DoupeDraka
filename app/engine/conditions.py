"""Combat conditions — persisted engine state with mechanical effect."""

from __future__ import annotations

from copy import deepcopy
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .models import CharacterState, MonsterState
    from .service import GameEngine

from .saving_throws import SavingThrowRequest, format_saving_throw_lines, perform_saving_throw
from .srd_catalog import require_condition_id

PARALYZED_ID = "paralyzed"
DAZED_ID = "dazed"
TURNED_ID = "turned"
DISADVANTAGE_NEXT_ATTACK = "disadvantage_next_attack"
ADVANTAGE_NEXT_ATTACK = "advantage_next_attack"
UNCONSCIOUS_ID = "unconscious"

DODGE_ENDING_CONDITIONS = frozenset({
    "grappled",
    "incapacitated",
    "paralyzed",
    "petrified",
    "restrained",
    "stunned",
    "unconscious",
})

REPEAT_SAVE_END_OF_TURN = frozenset({PARALYZED_ID})

# SRD 5.1 appendix conditions. Flags name hooks this module already applies.
# Clauses in "unmapped" have no matching predicate (do not invent one here).
# Paralyzed, unconscious (monsters), dazed, sanctuary, and invisible stay on
# their existing helpers — paralyzed's melee-crit and turn-skip are not generic.
SRD_CONDITION_RULES: dict[str, dict[str, object]] = {
    "blinded": {
        "attack_disadvantage": True,
        "attacks_against_advantage": True,
        "unmapped": ("automatically fails ability checks that require sight",),
    },
    "charmed": {
        "unmapped": (
            "cannot attack the charmer or target them with harmful effects",
            "the charmer has advantage on social ability checks",
        ),
    },
    "deafened": {
        "unmapped": ("automatically fails ability checks that require hearing",),
    },
    "exhaustion": {
        "unmapped": ("six stacked levels; condition records have no exhaustion level",),
    },
    "frightened": {
        # Attack disadvantage is not this flag. It applies only while the fear
        # source is in line of sight (see player/monster frightened helpers).
        "unmapped": (
            "disadvantage on ability checks while the source of fear is in line of sight",
            "cannot willingly move closer to the source of fear",
        ),
    },
    "grappled": {
        "unmapped": (
            "speed becomes 0",
            "ends if the grappler is incapacitated or the target leaves reach",
        ),
    },
    "incapacitated": {
        "unmapped": ("cannot take actions or reactions; turn-skip is paralyzed-specific",),
    },
    "invisible": {
        "unmapped": (
            "already modeled as character.invisible (attackers have disadvantage, not this id)",
        ),
    },
    "petrified": {
        "unmapped": (
            "incapacitated, cannot move, auto-fail Strength and Dexterity saves",
            "attacks against have advantage",
            "resistance to all damage; poison and disease suspended",
        ),
    },
    "poisoned": {
        "attack_disadvantage": True,
        "unmapped": ("disadvantage on ability checks",),
    },
    "prone": {
        # Not generic attack disadvantage. Own attack rolls are disadvantaged.
        # Attacks against a prone creature depend on distance (within 5 feet:
        # advantage; otherwise disadvantage). Crawl/stand is still unmapped.
        "unmapped": (
            "only movement is crawl until standing; standing costs half movement",
        ),
    },
    "restrained": {
        "attack_disadvantage": True,
        "attacks_against_advantage": True,
        "unmapped": ("speed becomes 0", "disadvantage on Dexterity saving throws"),
    },
    "stunned": {
        "unmapped": (
            "incapacitated, cannot move, auto-fail Strength and Dexterity saves",
            "attacks against have advantage",
            "turn-skip is paralyzed-specific",
        ),
    },
    "unconscious": {
        "unmapped": (
            "player 0 HP uses death_state, not this id",
            "monster slumber uses the unconscious id via apply_sleep_unconscious",
            "drop held items, fall prone, auto-fail Strength and Dexterity saves, nearby hits are critical",
        ),
    },
}


def _conditions(character: CharacterState) -> list[dict]:
    raw = getattr(character, "conditions", None)
    if not raw:
        character.conditions = []
        return character.conditions
    return raw


def has_condition(character: CharacterState, condition_id: str) -> bool:
    return any(c.get("condition_id") == condition_id for c in _conditions(character))


def monster_conditions(monster: MonsterState) -> list[dict]:
    raw = getattr(monster, "conditions", None)
    if not raw:
        monster.conditions = []
        return monster.conditions
    return raw


def monster_has_condition(monster: MonsterState, condition_id: str) -> bool:
    return any(c.get("condition_id") == condition_id for c in monster_conditions(monster))


def apply_player_condition(
    character: CharacterState,
    condition_id: str,
    source_id: str,
    *,
    applied_at_round: int,
    duration_rounds: int | None = None,
    repeat_save_ability: str | None = None,
    repeat_save_dc: int | None = None,
) -> None:
    require_condition_id(condition_id)
    conditions = _conditions(character)
    conditions[:] = [c for c in conditions if c.get("condition_id") != condition_id]
    conditions.append(
        {
            "condition_id": condition_id,
            "source_id": source_id,
            "applied_at_round": applied_at_round,
            "duration_rounds": duration_rounds,
            "repeat_save_ability": repeat_save_ability,
            "repeat_save_dc": repeat_save_dc,
        }
    )
    if condition_id in DODGE_ENDING_CONDITIONS:
        character.dodging = False


def apply_monster_condition(
    monster: MonsterState,
    condition_id: str,
    source_id: str,
    *,
    applied_at_round: int,
) -> None:
    require_condition_id(condition_id)
    conditions = monster_conditions(monster)
    conditions[:] = [c for c in conditions if c.get("condition_id") != condition_id]
    conditions.append(
        {
            "condition_id": condition_id,
            "source_id": source_id,
            "applied_at_round": applied_at_round,
        }
    )


def clear_condition(character: CharacterState, condition_id: str) -> bool:
    before = len(_conditions(character))
    character.conditions = [c for c in _conditions(character) if c.get("condition_id") != condition_id]
    return len(character.conditions) < before


def player_paralyzed(character: CharacterState) -> bool:
    return has_condition(character, PARALYZED_ID)


def player_dazed(character: CharacterState) -> bool:
    return has_condition(character, DAZED_ID)


def player_dodge_active(character: CharacterState) -> bool:
    """Return whether the SRD Dodge benefit is still active, expiring invalid states."""
    if not getattr(character, "dodging", False):
        return False
    if (
        int(getattr(character, "speed", 0) or 0) <= 0
        or int(getattr(character, "hp", 0) or 0) <= 0
        or any(
            has_condition(character, condition_id)
            for condition_id in DODGE_ENDING_CONDITIONS
        )
    ):
        character.dodging = False
        return False
    return True


def _rules_flag(has_id, flag: str) -> bool:
    return any(
        bool(rule.get(flag)) and has_id(condition_id)
        for condition_id, rule in SRD_CONDITION_RULES.items()
    )


def player_attacks_with_disadvantage_from_conditions(character: CharacterState) -> bool:
    return player_dazed(character) or _rules_flag(
        lambda condition_id: has_condition(character, condition_id),
        "attack_disadvantage",
    )


def player_save_forced_failure(character: CharacterState, ability: str) -> bool:
    if not player_paralyzed(character):
        return False
    return ability in {"strength", "dexterity"}


def player_action_blocked(character: CharacterState) -> bool:
    return player_paralyzed(character)


def attacks_against_player_have_advantage(character: CharacterState) -> bool:
    return player_paralyzed(character) or _rules_flag(
        lambda condition_id: has_condition(character, condition_id),
        "attacks_against_advantage",
    )


def monster_attacks_with_disadvantage(monster: MonsterState) -> bool:
    """SRD conditions that impose disadvantage on the creature's own attack rolls."""
    return _rules_flag(
        lambda condition_id: monster_has_condition(monster, condition_id),
        "attack_disadvantage",
    )


def monster_grants_advantage_to_attackers(monster: MonsterState) -> bool:
    """SRD conditions that grant advantage on attacks against this creature."""
    return _rules_flag(
        lambda condition_id: monster_has_condition(monster, condition_id),
        "attacks_against_advantage",
    )


PRONE_ID = "prone"
FRIGHTENED_ID = "frightened"


def _condition_record(entries: list[dict], condition_id: str) -> dict | None:
    for cond in entries:
        if cond.get("condition_id") == condition_id:
            return cond
    return None


def prone_target_roll_flags(distance_ft: int) -> tuple[bool, bool]:
    """Attack rolls against a prone creature: (advantage, disadvantage).

    SRD: advantage if the attacker is within 5 feet; otherwise disadvantage.
    This is not a blanket disadvantage on every roll involving prone.
    """
    from .combat_positioning import MELEE_REACH_FT

    if max(0, int(distance_ft)) <= MELEE_REACH_FT:
        return True, False
    return False, True


def _fear_source_in_sight(
    source_id: str,
    present_ids: set[str],
    *,
    viewer_blinded: bool,
    source_unseen: bool,
) -> bool:
    if viewer_blinded or source_unseen:
        return False
    token = (source_id or "").strip().casefold()
    if not token:
        return False
    return token in {item.strip().casefold() for item in present_ids if item and str(item).strip()}


def player_frightened_attack_disadvantage(
    character: CharacterState,
    monster: MonsterState | None,
) -> bool:
    """Disadvantage on the frightened creature's attacks only while the source is visible."""
    if monster is None or not has_condition(character, FRIGHTENED_ID):
        return False
    record = _condition_record(_conditions(character), FRIGHTENED_ID)
    if record is None:
        return False
    from .encounters import monster_template_key

    present = {
        str(getattr(monster, "template_key", "") or ""),
        str(getattr(monster, "name", "") or ""),
        monster_template_key(monster),
    }
    return _fear_source_in_sight(
        str(record.get("source_id") or ""),
        present,
        viewer_blinded=has_condition(character, "blinded"),
        source_unseen=False,
    )


def monster_frightened_attack_disadvantage(
    monster: MonsterState,
    character: CharacterState,
) -> bool:
    if not monster_has_condition(monster, FRIGHTENED_ID):
        return False
    record = _condition_record(monster_conditions(monster), FRIGHTENED_ID)
    if record is None:
        return False
    present = {"player", "hero", str(getattr(character, "name", "") or "")}
    flags = getattr(character, "combat_flags", {}) or {}
    return _fear_source_in_sight(
        str(record.get("source_id") or ""),
        present,
        viewer_blinded=monster_has_condition(monster, "blinded"),
        source_unseen=bool(getattr(character, "invisible", False) or flags.get("hidden")),
    )


def strike_modifiers_against_player(
    character: CharacterState,
    monster: MonsterState,
    *,
    extra_disadvantage: bool = False,
) -> tuple[bool, bool]:
    """Advantage and disadvantage for one monster attack roll against the player.

    Any advantage and any disadvantage cancel to a straight roll.
    A prone attacker has disadvantage on its own attack. A prone defender
    grants advantage within 5 feet and disadvantage beyond that.
    Frightened disadvantages the attacker only while the fear source is in sight.
    """
    distance = max(0, int(getattr(character, "combat_distance_ft", 0) or 0))
    dodge_active = player_dodge_active(character)
    attacker_visible = (
        not has_condition(character, "blinded")
        and not monster_has_condition(monster, "invisible")
    )
    disadvantage = (
        bool(extra_disadvantage)
        or monster_attacks_with_disadvantage(monster)
        or (dodge_active and attacker_visible)
    )
    if monster_has_condition(monster, PRONE_ID):
        disadvantage = True
    if monster_frightened_attack_disadvantage(monster, character):
        disadvantage = True
    if getattr(character, "invisible", False):
        disadvantage = True
    advantage = attacks_against_player_have_advantage(character)
    if has_condition(character, PRONE_ID):
        prone_advantage, prone_disadvantage = prone_target_roll_flags(distance)
        advantage = advantage or prone_advantage
        disadvantage = disadvantage or prone_disadvantage
    if advantage and disadvantage:
        return False, False
    return advantage, disadvantage


def monster_incapacitated(monster: MonsterState) -> bool:
    """Incapacitated hostiles within 5 ft do not impose ranged-in-melee disadvantage."""
    return monster_has_condition(monster, PARALYZED_ID) or monster_has_condition(monster, UNCONSCIOUS_ID)


def monster_unconscious(monster: MonsterState) -> bool:
    return monster_has_condition(monster, UNCONSCIOUS_ID)


def clear_monster_unconscious(monster: MonsterState) -> bool:
    if not monster_unconscious(monster):
        return False
    monster.conditions = [
        c for c in monster_conditions(monster) if c.get("condition_id") != UNCONSCIOUS_ID
    ]
    return True


def wake_monster_on_damage(monster: MonsterState, damage: int) -> list[str]:
    if damage <= 0 or not monster_unconscious(monster):
        return []
    clear_monster_unconscious(monster)
    return [f"{monster.name} jolts awake from the pain."]


def monster_next_attack_advantage(monster: MonsterState) -> bool:
    return monster_has_condition(monster, ADVANTAGE_NEXT_ATTACK)


def consume_monster_advantage(monster: MonsterState) -> bool:
    if not monster_has_condition(monster, ADVANTAGE_NEXT_ATTACK):
        return False
    monster.conditions = [
        c for c in monster_conditions(monster) if c.get("condition_id") != ADVANTAGE_NEXT_ATTACK
    ]
    return True


def monster_next_attack_disadvantage(monster: MonsterState) -> bool:
    return monster_has_condition(monster, DISADVANTAGE_NEXT_ATTACK)


def monster_is_turned(monster: MonsterState) -> bool:
    return monster_has_condition(monster, TURNED_ID)


def clear_monster_turned(monster: MonsterState) -> bool:
    if not monster_is_turned(monster):
        return False
    monster.conditions = [
        c for c in monster_conditions(monster) if c.get("condition_id") != TURNED_ID
    ]
    return True


def consume_monster_disadvantage(monster: MonsterState) -> bool:
    if not monster_has_condition(monster, DISADVANTAGE_NEXT_ATTACK):
        return False
    monster.conditions = [
        c for c in monster_conditions(monster) if c.get("condition_id") != DISADVANTAGE_NEXT_ATTACK
    ]
    return True


def condition_labels(character: CharacterState) -> list[str]:
    return [str(c.get("condition_id", "")) for c in _conditions(character) if c.get("condition_id")]


def tick_condition_durations(character: CharacterState) -> None:
    """Decrement round-based durations at end of relevant turns."""
    kept: list[dict] = []
    for cond in _conditions(character):
        remaining = cond.get("duration_rounds")
        if remaining is None:
            kept.append(cond)
            continue
        remaining = int(remaining) - 1
        if remaining > 0:
            cond = deepcopy(cond)
            cond["duration_rounds"] = remaining
            kept.append(cond)
    character.conditions = kept


def try_player_repeat_saves(engine: "GameEngine", character: CharacterState) -> list[str]:
    """End of player turn — repeat saves for conditions that allow them (SRD)."""
    events: list[str] = []
    for cond in list(_conditions(character)):
        cid = cond.get("condition_id")
        if cid not in REPEAT_SAVE_END_OF_TURN:
            continue
        ability = cond.get("repeat_save_ability")
        dc = cond.get("repeat_save_dc")
        if not ability or dc is None:
            continue
        request = SavingThrowRequest(
            ability=str(ability),
            dc=int(dc),
            source="condition",
            source_id=str(cond.get("source_id", cid)),
        )
        result = perform_saving_throw(engine, character, request)
        events.extend(
            format_saving_throw_lines(
                result,
                context=f"End of your turn — repeat save to end {cid}.",
            )
        )
        if result.success:
            clear_condition(character, str(cid))
            events.append(f"The {cid} effect ends.")
    return events


def apply_dazed_on_failed_save(
    character: CharacterState,
    source_id: str,
) -> list[str]:
    apply_player_condition(
        character,
        DAZED_ID,
        source_id,
        applied_at_round=character.combat_round,
        duration_rounds=2,
    )
    return [
        "The Bell Chorus leaves you dazed — disadvantage on attack rolls until the end of your next turn."
    ]


def apply_paralysis_on_failed_save(
    engine: "GameEngine",
    character: CharacterState,
    source_id: str,
) -> list[str]:
    apply_player_condition(
        character,
        PARALYZED_ID,
        source_id,
        applied_at_round=character.combat_round,
        duration_rounds=10,
        repeat_save_ability="constitution",
        repeat_save_dc=10,
    )
    return ["You fail the save. You are paralyzed (incapacitated)."]


def apply_guiding_bolt_advantage(monster: MonsterState, source_id: str, round_no: int) -> list[str]:
    apply_monster_condition(
        monster,
        ADVANTAGE_NEXT_ATTACK,
        source_id,
        applied_at_round=round_no,
    )
    return [
        f"The next attack roll against {monster.name} has advantage from Guiding Bolt's light."
    ]


def apply_sleep_unconscious(monster: MonsterState, source_id: str, round_no: int) -> list[str]:
    apply_monster_condition(
        monster,
        UNCONSCIOUS_ID,
        source_id,
        applied_at_round=round_no,
    )
    return [f"{monster.name} falls into a magical slumber and cannot act."]


def apply_mockery_disadvantage(monster: MonsterState, source_id: str, round_no: int) -> list[str]:
    apply_monster_condition(monster, DISADVANTAGE_NEXT_ATTACK, source_id, applied_at_round=round_no)
    return ["The target loses focus — disadvantage on its next attack roll."]
