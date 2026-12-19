"""D20, skill, ability, and saving-throw resolution for GameEngine."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .character_creation import SKILL_ABILITIES
from .combat_effects import ENEMY_SAVE_ABILITIES, resolve_save_effect
from .models import CharacterState, RollResult
from .saving_throws import SavingThrowRequest, perform_saving_throw, roll_result_compat

if TYPE_CHECKING:
    from .service import GameEngine


class EngineChecks:
    """Rolls and checks — owned by GameEngine."""

    __slots__ = ("_engine",)

    def __init__(self, engine: GameEngine) -> None:
        self._engine = engine

    def d20_check(self, character: CharacterState, modifier: int) -> tuple[RollResult, str]:
        from .race_features import halfling_lucky_reroll

        game = self._engine
        roll = game.roll("1d20", modifier)
        natural, note = halfling_lucky_reroll(
            character,
            roll.values[0],
            lambda: game.rng.randint(1, 20),
        )
        if natural != roll.values[0]:
            total = natural + modifier
            roll = RollResult(roll.dice, (natural,), modifier, total)
        return roll, note

    def d20_check_with_advantage(
        self, character: CharacterState, modifier: int, advantage: bool
    ) -> tuple[RollResult, str]:
        if not advantage:
            return self.d20_check(character, modifier)
        first, note_a = self.d20_check(character, modifier)
        second, note_b = self.d20_check(character, modifier)
        chosen = first if first.total >= second.total else second
        return chosen, (note_a + note_b).strip()

    def ability_check(
        self, character: CharacterState, ability: str, dc: int
    ) -> tuple[RollResult, bool, str]:
        from .concentration import consume_guidance_bonus

        bonus, guidance_note = consume_guidance_bonus(character)
        game = self._engine
        result, note = self.d20_check(
            character, game.modifier(character.abilities[ability]) + bonus
        )
        return result, result.total >= dc, note + guidance_note

    def resolve_saving_throw(self, character: CharacterState, request: SavingThrowRequest):
        return perform_saving_throw(self._engine, character, request)

    def saving_throw(
        self, character: CharacterState, ability: str, dc: int
    ) -> tuple[RollResult, bool, str]:
        request = SavingThrowRequest(
            ability=ability,
            dc=dc,
            source="action",
            source_id="explicit_save",
        )
        outcome = perform_saving_throw(self._engine, character, request)
        return roll_result_compat(outcome), outcome.success, outcome.lucky_note

    def enemy_save_ability(
        self,
        character: CharacterState,
        monster_key: str,
        trigger: str,
    ) -> tuple[list[str], dict]:
        ability_def = ENEMY_SAVE_ABILITIES.get(monster_key)
        if ability_def is None or ability_def.trigger != trigger:
            return [], {}
        from .combat_effects import ONCE_PER_COMBAT_SAVE_IDS, _combat_save_flag

        if ability_def.source_id in ONCE_PER_COMBAT_SAVE_IDS:
            flag = _combat_save_flag(ability_def)
            if character.quest_flags.get(flag):
                return [], {}
            character.quest_flags[flag] = True
        result, damage, events = resolve_save_effect(self._engine, character, ability_def)
        from .conditions import condition_labels

        return events, {
            "save": result.to_facts(),
            "damage": damage,
            "ability_id": ability_def.source_id,
            "conditions": condition_labels(character),
        }

    def skill_modifier(self, character: CharacterState, skill: str) -> int:
        from .class_features import skill_proficiency_multiplier

        game = self._engine
        ability = SKILL_ABILITIES.get(skill, "dexterity")
        base = game.modifier(character.abilities.get(ability, 10))
        return base + skill_proficiency_multiplier(character, skill)

    def skill_check(
        self,
        character: CharacterState,
        skill: str,
        dc: int,
        *,
        stonework: bool = False,
    ) -> tuple[RollResult, bool, str]:
        from .concentration import consume_guidance_bonus
        from .race_features import stonecunning_bonus

        modifier = self.skill_modifier(character, skill) + stonecunning_bonus(character, skill, stonework=stonework)
        guidance_bonus, guidance_note = consume_guidance_bonus(character)
        modifier += guidance_bonus
        extra = ""
        if stonecunning_bonus(character, skill, stonework=stonework):
            extra = " (Stonecunning)"
        skill_key = skill.casefold()
        advantage = False
        if skill_key == "perception" and character.quest_flags.pop("light_perception_ready", None):
            advantage = True
            extra += " (Light — advantage)"
        if skill_key in {"dexterity", "sleight of hand"} and character.quest_flags.pop("mage_hand_ready", None):
            advantage = True
            extra += " (Mage Hand — advantage)"
        if skill_key == "stealth" and character.quest_flags.pop("muted_brass_stealth_ready", None):
            advantage = True
            extra += " (Muted brass dust — advantage)"
        from app.e2e_rng import E2E_PIN_NEXT_SKILL_SUCCESS, parse_e2e_rng_base

        if parse_e2e_rng_base() is not None and character.quest_flags.pop(
            E2E_PIN_NEXT_SKILL_SUCCESS, None
        ):
            natural = 20
            result = RollResult("1d20", (natural,), modifier, natural + modifier)
            return result, result.total >= dc, extra + guidance_note + " (E2E skill pin)"
        result, note = self.d20_check_with_advantage(character, modifier, advantage)
        return result, result.total >= dc, note + extra + guidance_note