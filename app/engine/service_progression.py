"""Level-ups, XP grants, and chapter boss rewards for GameEngine."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .catalog import CLASSES
from .engine_constants import XP_THRESHOLD
from .encounters import monster_allowed_for_character
from .models import CharacterState
from .ruleset_v1 import MAX_MVP_LEVEL
from .spells import advance_spellcasting, ensure_spellcasting, learn_level_up_spells

if TYPE_CHECKING:
    from .service import GameEngine


class ProgressionSurface:
    """XP and level-up orchestration — owned by GameEngine."""

    __slots__ = ("_engine",)

    def __init__(self, engine: GameEngine) -> None:
        self._engine = engine

    def level_up(self, character: CharacterState) -> tuple[list[str], dict]:
        from .class_features import apply_level_up_class_features
        from .level_progression import hp_gain_on_level_up

        if character.level >= MAX_MVP_LEVEL or character.xp < XP_THRESHOLD:
            if character.level >= MAX_MVP_LEVEL:
                character.xp = min(character.xp, XP_THRESHOLD - 1)
            return [], {}
        if character.hp <= 0:
            return [], {}
        ensure_spellcasting(character)
        character.xp -= XP_THRESHOLD
        character.level += 1
        spec = CLASSES[character.character_class]
        hp_gained = hp_gain_on_level_up(character)
        character.max_hp += hp_gained
        character.hp = min(character.max_hp, character.hp + hp_gained)
        character.mana += spec.mana
        character.max_mana = character.mana
        advance_spellcasting(character)
        new_spells = learn_level_up_spells(character, self._engine.rng)
        class_features_gained, class_features_deferred = apply_level_up_class_features(character)
        facts = {
            "new_level": character.level,
            "hp_gained": hp_gained,
            "current_hp": character.hp,
            "max_hp": character.max_hp,
            "spell_slots": dict(character.spell_slots),
            "max_spell_slots": dict(character.max_spell_slots),
            "new_spells": new_spells,
            "class_features_gained": class_features_gained,
            "class_features_deferred": class_features_deferred,
        }
        events = [
            f"LEVEL UP! You are now level {character.level}. Your maximum and current HP increase by {hp_gained}."
        ]
        if class_features_gained:
            events.append(f"New class features: {', '.join(class_features_gained)}.")
        if class_features_deferred:
            events.append(
                "Future progression (not yet available in combat): "
                + ", ".join(class_features_deferred)
                + "."
            )
        if new_spells:
            events.append(f"New spells learned or prepared: {', '.join(new_spells)}.")
        return events, facts

    def grant_xp(self, character: CharacterState, amount: int) -> tuple[list[str], dict]:
        from .chapter_one_progression import apply_xp_with_level_ups

        return apply_xp_with_level_ups(character, amount, self.level_up)

    @staticmethod
    def chapter_one_boss_rewards(character: CharacterState, monster_key: str) -> list[str]:
        from .economy_balance import CHAPTER_BOSS_GOLD_GP

        if monster_key != "bell_warden":
            return []
        if not monster_allowed_for_character(character, "bell_warden"):
            return []
        if character.quest_flags.get("chapter_one_complete"):
            return []
        character.quest_flags["chapter_one_complete"] = True
        character.gold += CHAPTER_BOSS_GOLD_GP
        from .npc_interactions import bell_warden_defeat_echo_lines

        lines = [
            "Chapter complete: the shrine's bells fall silent. "
            f"You claim {CHAPTER_BOSS_GOLD_GP} gold from the vault and earn a clear route back to the surface.",
            "Return to Caldus at the Shrine of the Forgotten — he will want to hear how the Warden fell, "
            "and what still stirs beneath the quiet.",
        ]
        lines.extend(bell_warden_defeat_echo_lines(character.quest_flags))
        return lines