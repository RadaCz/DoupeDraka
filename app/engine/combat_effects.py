"""Player-facing saving throw triggers: enemy abilities, hazards, monster abilities."""

from __future__ import annotations

from dataclasses import dataclass

from .conditions import apply_paralysis_on_failed_save
from .models import CharacterState
from .saving_throws import SavingThrowRequest, SavingThrowResult, format_saving_throw_lines

if False:  # TYPE_CHECKING without import cycle
    from .service import GameEngine

OnFail = str  # "full" | "half" | "none"
OnSuccess = str  # "full" | "half" | "none"


@dataclass(frozen=True)
class SaveEffectDefinition:
    ability: str
    dc: int
    damage_dice: str
    damage_bonus: int
    on_fail: OnFail
    on_success: OnSuccess
    source: str
    source_id: str
    context_en: str
    outcome_success_en: str
    outcome_fail_en: str
    on_fail_condition: str | None = None
    save_tags: tuple[str, ...] = ()
    damage_type: str = ""


@dataclass(frozen=True)
class EnemySaveAbility:
    monster_key: str
    trigger: str
    ability: str
    dc: int
    damage_dice: str
    damage_bonus: int
    on_fail: OnFail
    on_success: OnSuccess
    source: str
    source_id: str
    context_en: str
    outcome_success_en: str
    outcome_fail_en: str
    on_fail_condition: str | None = None
    save_tags: tuple[str, ...] = ()
    damage_type: str = ""


LOCATION_HAZARDS: dict[str, SaveEffectDefinition] = {
    "The Vault of Echoes": SaveEffectDefinition(
        ability="dexterity",
        dc=13,
        damage_dice="2d6",
        damage_bonus=0,
        on_fail="full",
        on_success="none",
        source="trap",
        source_id="vault_falling_stones",
        context_en="Loose stones shake free from the vault ceiling — dodge!",
        outcome_success_en="You leap aside as rubble crashes where you stood.",
        outcome_fail_en="The stones slam into you.",
    ),
}

ENEMY_SAVE_ABILITIES: dict[str, EnemySaveAbility] = {
    "ghoul": EnemySaveAbility(
        monster_key="ghoul",
        trigger="on_hit",
        ability="constitution",
        dc=10,
        damage_dice="",
        damage_bonus=0,
        on_fail="none",
        on_success="none",
        source="monster ability",
        source_id="ghoul_paralyzing_claws",
        context_en="The ghoul's claws carry paralytic venom — resist!",
        outcome_success_en="You shrug off the paralysis.",
        outcome_fail_en="Your muscles lock.",
        on_fail_condition="paralyzed",
    ),
    "kobold": EnemySaveAbility(
        monster_key="kobold",
        trigger="on_hit",
        ability="dexterity",
        dc=11,
        damage_dice="1d4",
        damage_bonus=0,
        on_fail="full",
        on_success="none",
        source="monster ability",
        source_id="kobold_caustic_spittle",
        context_en="The kobold spits alchemical froth — dodge or burn!",
        outcome_success_en="You avoid the worst of the spittle.",
        outcome_fail_en="Burning acid spatters your armor gaps.",
    ),
    "giant_spider": EnemySaveAbility(
        monster_key="giant_spider",
        trigger="on_hit",
        ability="constitution",
        dc=11,
        damage_dice="2d6",
        damage_bonus=0,
        on_fail="full",
        on_success="half",
        source="monster ability",
        source_id="giant_spider_venom",
        context_en="Venom pumps through the bite — Constitution save!",
        outcome_success_en="You resist the worst of the venom.",
        outcome_fail_en="Poison spreads from the bite wound.",
        damage_type="poison",
    ),
}

ONCE_PER_COMBAT_SAVE_IDS = frozenset({"kobold_caustic_spittle"})

VAULT_HAZARD_FLAG = "vault_falling_stones_triggered"
# Second vault tremor after abandoning the captive — the DC+2 promise that cannot
# attach to the first stones (those must fire before the moral chips appear).
VAULT_GUILT_HAZARD_FLAG = "vault_guilt_stones_triggered"


def _apply_damage_multiplier(base: int, mode: str) -> int:
    if mode == "none" or mode == "":
        return 0
    if mode == "half":
        return max(0, base // 2)
    return max(0, base)


def _combat_save_flag(definition: SaveEffectDefinition | EnemySaveAbility) -> str:
    return f"combat_save_used_{definition.source_id}"


def resolve_save_effect(
    engine: "GameEngine",
    character: CharacterState,
    definition: SaveEffectDefinition | EnemySaveAbility,
) -> tuple[SavingThrowResult, int, list[str]]:
    request = SavingThrowRequest(
        ability=definition.ability,
        dc=definition.dc,
        source=definition.source,
        source_id=definition.source_id,
        tags=definition.save_tags,
    )
    result = engine.resolve_saving_throw(character, request)
    events = format_saving_throw_lines(result, context=definition.context_en)
    damage = 0
    if definition.damage_dice:
        rolled = engine.roll(definition.damage_dice, definition.damage_bonus)
        if result.success:
            damage = _apply_damage_multiplier(rolled.total, definition.on_success)
            tail = definition.outcome_success_en
        else:
            damage = _apply_damage_multiplier(rolled.total, definition.on_fail)
            tail = definition.outcome_fail_en
        if damage > 0:
            from .race_features import apply_poison_damage_resistance

            reduced, resist_note = apply_poison_damage_resistance(
                character, damage, damage_type=definition.damage_type,
            )
            damage = reduced
            if resist_note:
                events.append(resist_note.strip())
            character.hp = max(0, character.hp - damage)
            events.append(f"{tail} You take {damage} damage. Your HP: {character.hp}/{character.max_hp}.")
        else:
            events.append(f"{tail} You take no damage.")
    else:
        tail = definition.outcome_success_en if result.success else definition.outcome_fail_en
        events.append(tail)

    if not result.success and definition.on_fail_condition == "paralyzed":
        events.extend(apply_paralysis_on_failed_save(engine, character, definition.source_id))

    if damage > 0 and character.hp == 0:
        events.extend(engine._recover_from_combat_defeat(character))  # type: ignore[attr-defined]

    return result, damage, events


def _vault_explore_verb(action: str) -> bool:
    lowered = action.casefold()
    return any(word in lowered for word in ("explore", "look", "search", "investigate", "scout"))


def _with_vault_dc_bonus(definition: SaveEffectDefinition, dc_bonus: int) -> SaveEffectDefinition:
    if dc_bonus <= 0:
        return definition
    return SaveEffectDefinition(
        ability=definition.ability,
        dc=definition.dc + dc_bonus,
        damage_dice=definition.damage_dice,
        damage_bonus=definition.damage_bonus,
        on_fail=definition.on_fail,
        on_success=definition.on_success,
        source=definition.source,
        source_id=definition.source_id,
        context_en=definition.context_en,
        outcome_success_en=definition.outcome_success_en,
        outcome_fail_en=definition.outcome_fail_en,
        on_fail_condition=definition.on_fail_condition,
        save_tags=definition.save_tags,
        damage_type=definition.damage_type,
    )


def try_vault_hazard(
    engine: "GameEngine",
    character: CharacterState,
    action: str,
) -> tuple[list[str], dict] | None:
    if character.location != "The Vault of Echoes":
        return None
    if not _vault_explore_verb(action):
        return None

    from .chapter_one_prep import PRISONER_ABANDONED_FLAG, vault_hazard_dc_bonus

    base = LOCATION_HAZARDS["The Vault of Echoes"]

    # First falling stones — surfaces the captive moral; abandon bonus cannot apply yet.
    if not character.quest_flags.get(VAULT_HAZARD_FLAG):
        character.quest_flags[VAULT_HAZARD_FLAG] = True
        definition = _with_vault_dc_bonus(base, vault_hazard_dc_bonus(character.quest_flags))
        result, damage, events = resolve_save_effect(engine, character, definition)
        facts = {
            "save": result.to_facts(),
            "damage": damage,
            "hazard_id": definition.source_id,
        }
        return events, facts

    # After abandon: one guilt tremor so the promised DC+2 actually lands in play.
    if (
        character.quest_flags.get(PRISONER_ABANDONED_FLAG)
        and not character.quest_flags.get(VAULT_GUILT_HAZARD_FLAG)
    ):
        character.quest_flags[VAULT_GUILT_HAZARD_FLAG] = True
        dc_bonus = vault_hazard_dc_bonus(character.quest_flags)
        guilt = SaveEffectDefinition(
            ability=base.ability,
            dc=base.dc + dc_bonus,
            damage_dice=base.damage_dice,
            damage_bonus=base.damage_bonus,
            on_fail=base.on_fail,
            on_success=base.on_success,
            source=base.source,
            source_id="vault_guilt_stones",
            context_en=(
                "The chains behind you answer — more stone breaks free, sharper for the guilt."
            ),
            outcome_success_en="You scramble clear as the answering rubble smashes the floor.",
            outcome_fail_en="Guilt-timed stone catches you before you can move.",
            on_fail_condition=base.on_fail_condition,
            save_tags=base.save_tags,
            damage_type=base.damage_type,
        )
        result, damage, events = resolve_save_effect(engine, character, guilt)
        events.insert(
            0,
            "Guilt for the chained prisoner makes the vault feel sharper — save DC increased.",
        )
        facts = {
            "save": result.to_facts(),
            "damage": damage,
            "hazard_id": guilt.source_id,
            "dc_bonus": dc_bonus,
        }
        return events, facts

    return None


def has_ability_drain(character: CharacterState) -> bool:
    drain = getattr(character, "ability_drain", None) or {}
    return any(int(amount or 0) > 0 for amount in drain.values())


def apply_shadow_strength_drain(engine: "GameEngine", character: CharacterState) -> list[str]:
    """SRD Strength Drain on a shadow hit. The die and the death threshold come from the extract."""
    from .srd_shadow_drain import shadow_strength_drain

    spec = shadow_strength_drain()
    rolled = engine.roll(str(spec["strength_dice"]), 0)
    current = int(character.abilities.get("strength", 10))
    loss = min(rolled.total, max(0, current))
    new_score = current - loss
    character.abilities["strength"] = new_score
    drain = dict(getattr(character, "ability_drain", None) or {})
    drain["strength"] = int(drain.get("strength", 0)) + loss
    character.ability_drain = drain
    events = [f"Strength Drain: your Strength drops by {loss} (now {new_score})."]
    if new_score <= int(spec["dies_at_strength"]):
        events.append("Your Strength is gone — the shadow's touch kills you.")
        character.hp = 0
    return events


def restore_ability_drain(character: CharacterState) -> list[str]:
    """Return ability scores reduced by Strength Drain. SRD: a short or long rest ends it."""
    drain = dict(getattr(character, "ability_drain", None) or {})
    notes: list[str] = []
    for ability, amount in drain.items():
        restored = int(amount or 0)
        if restored <= 0:
            continue
        character.abilities[ability] = int(character.abilities.get(ability, 10)) + restored
        notes.append(f"Your {ability} returns to {character.abilities[ability]}.")
    character.ability_drain = {}
    return notes
